# Start here: what each document is for

Last update: 29 December 2026. Click a file name to open it. You do not need to read everything: the first table is enough to
understand the whole study.

## Read these first, in this order

| Order | File | What you learn | Length |
|---|---|---|---|
| 1 | [PLAN.md](PLAN.md) | The steps of the study and when each one is finished | Medium |
| 2 | [DECISIONS.md](DECISIONS.md) | Every decision: what, why, how and where. Also the options we did not use | Medium |
| 3 | [results.md](results.md) | All results in tables, with the answers to the five research questions | Medium |
| 4 | [REVIEW.md](REVIEW.md) | Problems found in each step and how they were fixed | Medium |
| 5 | [SCRIPTS.md](SCRIPTS.md) | Every script: its step, its time and its date | Short |

## Find an answer fast

| Your question | Open |
|---|---|
| What does this hard word mean? | [TERMS.md](TERMS.md) |
| How does the whole method work, with real numbers? | [TEN_SAMPLES.md](TEN_SAMPLES.md) |
| Why did we choose this method, model or setting? | [DECISIONS.md](DECISIONS.md) |
| Which options did we leave out, and why? | [DECISIONS.md, part H](DECISIONS.md#h-options-we-did-not-use) |
| What is the score or energy of a method? | [results.md](results.md) |
| How was the energy measured? | [measurement_protocol.md](measurement_protocol.md) |
| Why were the energy runs repeated? | [REVIEW.md](REVIEW.md), Step 7 |
| Why these seven machine learning models? | [ml_protocol.md](ml_protocol.md) |
| How did each of the seven models do? | [results.md, seven models](results.md#seven-models-as-query-routers-step-11) |
| Which script made this file? | [FILES.md](FILES.md) |
| How long did a run take, and when was it done? | [SCRIPTS.md](SCRIPTS.md) |
| Where do the data, model and tools come from? | [SOURCES.md](SOURCES.md) |
| What did an earlier paper do or find? | [LITERATURE.md](LITERATURE.md) |
| What is done and what is left? | [PROGRESS.md](PROGRESS.md) |

## All files by topic

### Plan and progress
| File | What is inside |
|---|---|
| [PLAN.md](PLAN.md) | Steps, and a checklist of what the proposal promised |
| [PROGRESS.md](PROGRESS.md) | Status of each step and the list of pushes |
| [REVIEW.md](REVIEW.md) | Check of each step, problems, fixes and known risks |

### Decisions and methods
| File | What is inside |
|---|---|
| [DECISIONS.md](DECISIONS.md) | 32 decisions with reasons, and the options not used |
| [measurement_protocol.md](measurement_protocol.md) | Energy measurement step by step, laptop settings and limits |
| [ml_protocol.md](ml_protocol.md) | Query router: models, features, testing and the rule for choosing |

### To understand and explain the study
| File | What is inside |
|---|---|
| [TERMS.md](TERMS.md) | All hard words of the paper in simple English, and how this study uses them |
| [TEN_SAMPLES.md](TEN_SAMPLES.md) | The whole method calculated with 10 real questions. For understanding only, not a result |

### Results
| File | What is inside |
|---|---|
| [results.md](results.md) | Quality, energy, tests, extra measures, other RRF settings, router models and limits |

### Code, files and tools
| File | What is inside |
|---|---|
| [FILES.md](FILES.md) | Every folder and result file, and the script that makes it |
| [SCRIPTS.md](SCRIPTS.md) | Every script with its time and date |
| [NOTEBOOKS.md](NOTEBOOKS.md) | The Kaggle run that made the passage vectors |
| [tools.md](tools.md) | Installed programs, versions and why each is needed |

### Earlier research
| File | What is inside |
|---|---|
| [LITERATURE.md](LITERATURE.md) | Notes on the 12 papers. Long: use it to look things up |
| [LITERATURE_GAPS.md](LITERATURE_GAPS.md) | What the earlier papers leave open |
| [LITERATURE_FLOWS.md](LITERATURE_FLOWS.md) | How seven of the papers worked, as flowcharts |
| [SOURCES.md](SOURCES.md) | Origin of each data set, tool and idea, with paper numbers |
| [references.bib](references.bib) | The references in BibTeX format |

### Old notes, not needed now
| File | What is inside |
|---|---|
| [PATCHES.md](PATCHES.md) | How code arrived as patch files in the first days |
| [HOME_RUNBOOK.md](HOME_RUNBOOK.md) | Old list of commands for the pilot |

`faculty_suggestions/` holds private notes. It is only on the laptop and not on GitHub.

## What is not in this folder

| What | Where |
|---|---|
| The paper in Word and PDF | `../paper/` |
| The paper in LaTeX | `../latex-zip/` (only on the laptop) |
| The raw numbers behind every table | `../results/` |
| The code | `../scripts/` |
| Diagrams and the graph | `../paper/figures/` and `../results/figures/` |
| Four narrated videos (only on the laptop). To get an overview, start with `research_presentation.mp4` | `../videos/` |

**Not saved anywhere:** the run times of a few short scripts, and the four separate scores of the encoder test in Step 2 (only
the best one was noted).
