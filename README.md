# <Chess 2.0>

## The application

<A chess like game that will inlude new pieces. Eventually new boards or winning conditions.>

## The team

| Full name | GitHub username |
|-----------|-----------------|
| Jake Elliott    | @jakeelliott-uni    |
| Jonad Gabrielle Senolos    | @JGsenolos     |
| Hadi Zahid    | @hadizahid2026     |
| Ziad Ridwan    | @ziadridwan     |
| <name>    | @<username>     |

Note:  Be sure to [add all of the group members to as collaborators on this repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

<!-- Fill this in at Milestone 0. Teams of four: delete the fifth row.
     The GitHub username must be the one that authors your commits, so your work in the
     history can be matched to you - check yours with:  git log --format='%an <%ae>'
     Who owns which slice, and what each member contributed, go in CONTRIBUTIONS.md. -->

## Running it

```
python main.py
```

## Design

Built chess using a tkinter gui. Working to keep things modular and polymorphic, each board would be made as it's own GUI class, with a main menu that calls the start method from it. Pieces are made with a parent Piece class, and are assembled by the GUI that updates the board. Anything unrelated to the gameplay would be managed by the main menu. The network classes are meant to handle the client traffic with threading, and a queue poll loop to collect and pass on data to the GUI.

count_material() in helperFunctions.py
Time complexity: O(n)
Space complexity: O(log n)

## Required Files

| File | What it is |
|------|------------|
| [`MILESTONES.md`](MILESTONES.md) | **the project requirements** - all four milestones, what's due when |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | who owns which slice, and which commit proves each member did each topic |
| [`AI-USAGE.md`](AI-USAGE.md) | the AI policy, and your team's disclosure |

> **This file is yours.** The sections above are part of your Milestone 0 write-up - fill
> them in together, and fill in the slices table in `CONTRIBUTIONS.md` at the same time.
> From Milestone 1 on, grow "The application" and "Running it" into a real README for your
> project, and keep the team table, the tech plan, and these pointers.
