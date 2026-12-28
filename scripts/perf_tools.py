"""Small helper around `perf stat` so we can switch energy counting on and off.

How it works (see docs/measurement_protocol.md):
  1. perf starts with counting DISABLED (-D -1) and watches a control FIFO.
  2. We write "enable" / "disable" to the FIFO around the window we want.
  3. At the end we write one line to an end FIFO, the dummy workload
     finishes, perf exits normally and prints the totals.
No signals are used, so it also works when perf runs under sudo.
"""
import os, shlex, subprocess, tempfile, time

ENERGY_EVENTS = ["power/energy-pkg/", "power_core/energy-core/"]  # names on this Ryzen laptop (perf list | grep energy)


def perf_cmd():
    """PERF_CMD can be 'perf', 'sudo perf' or a full path."""
    return shlex.split(os.environ.get("PERF_CMD", "perf"))


def parse_csv(path):
    """Read `perf stat -x ,` output -> {event: (value, unit, run_ns, pct)}."""
    out = {}
    with open(path) as f:
        for line in f:
            p = line.strip().split(",")
            if len(p) < 4 or line.startswith("#"):
                continue
            try:
                val = float(p[0])
            except ValueError:  # "<not supported>" or "<not counted>"
                out[p[2]] = (None, p[1], None, None)
                continue
            run = float(p[3]) if p[3] else None
            pct = float(p[4]) if len(p) > 4 and p[4] else None
            if p[2] in out and out[p[2]][0] is not None:  # several rows (per core): add them up
                val += out[p[2]][0]
            out[p[2]] = (val, p[1], run, pct)
    return out


class PerfSession:
    def __init__(self, events, out_file, ack_timeout=20):
        self.events = events
        self.out_file = out_file
        self.ack_timeout = ack_timeout
        self.dir = tempfile.mkdtemp(prefix="perfctl_")
        self.ctl, self.ack, self.end = (os.path.join(self.dir, n) for n in ("ctl", "ack", "end"))
        for p in (self.ctl, self.ack, self.end):
            os.mkfifo(p)
        self.proc = None

    def start(self):
        cmd = perf_cmd() + ["stat", "-D", "-1", "-a", "-x", ",",
                            "-e", ",".join(self.events), "-o", self.out_file,
                            "--control", f"fifo:{self.ctl},{self.ack}",
                            "--", "bash", "-c", f"read _ < {shlex.quote(self.end)}"]
        self.proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True)
        # order matters: ctl for writing first, then ack for reading
        self.ctl_f = self._open_with_timeout(self.ctl, os.O_WRONLY)
        self.ack_f = self._open_with_timeout(self.ack, os.O_RDONLY)

    def _open_with_timeout(self, path, flags):
        t0 = time.time()
        while time.time() - t0 < self.ack_timeout:
            if self.proc.poll() is not None:
                raise RuntimeError("perf exited early:\n" + self.proc.stderr.read())
            try:
                return os.open(path, flags | os.O_NONBLOCK)
            except OSError:  # no reader yet (ENXIO)
                time.sleep(0.05)
        raise RuntimeError("perf did not open the control FIFO in time")

    def _cmd(self, word):
        os.write(self.ctl_f, (word + "\n").encode())
        t0, buf = time.time(), b""
        while time.time() - t0 < self.ack_timeout:
            try:
                buf += os.read(self.ack_f, 64)
            except BlockingIOError:
                pass
            if b"ack" in buf:
                return
            time.sleep(0.002)
        raise RuntimeError(f"no ack from perf for '{word}'")

    def enable(self):
        self._cmd("enable")

    def disable(self):
        self._cmd("disable")

    def finish(self):
        """Stop perf and return parsed totals."""
        fd = os.open(self.end, os.O_WRONLY)  # reader (bash) is waiting
        os.write(fd, b"x\n"); os.close(fd)
        err = self.proc.communicate(timeout=60)[1]
        for fd in (self.ctl_f, self.ack_f):
            os.close(fd)
        if self.proc.returncode != 0:
            raise RuntimeError(f"perf failed ({self.proc.returncode}):\n{err}")
        return parse_csv(self.out_file)
