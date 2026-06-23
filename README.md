# Ataxx!

**Project Description & Template** : https://www.overleaf.com/read/khdfckprxqtn#a952b1

## Setup

Run:

```bash
python3 -m venv venv
```

and then:

```
source venv/bin/activate
```

to create and activate your virtual environment. Note: You will need to activate your virtual environment every time you start a new shell. It should appear as:

```
(venv) <username@machine>:~/your/path/to/project$
```

To setup the game, clone this repository and install the dependencies. Be sure to have your virtual environment activated.

```bash
pip install -r requirements.txt
```

## Playing a game

The simulator requires you to specify which agents should compete against each other. As a starting point, we provide you with several agents that uses the game interface. Following these examples, your goal is to add your own agents using the techniques taught in class.

For example, to play the game using two copies of the provided random agent (which takes a random action every turn), run the following:

```bash
python simulator.py --player_1 random_agent --player_2 random_agent
```

This will spawn a random game board of size $N \times N$, and run the two agents of class [RandomAgent](agents/random_agent.py). You will be able to see their moves in the console.

## Visualizing a game

To visualize the moves within a game, use the `--display` flag. You can set the delay (in seconds) using `--display_delay` argument to better visualize the steps the agents take to win a game.

```bash
python simulator.py --player_1 random_agent --player_2 random_agent --display
```

## Play on your own!

To take control of one side of the game and compete against the random agent yourself, use a [`human_agent`](agents/human_agent.py) to play the game.

```bash
python simulator.py --player_1 human_agent --player_2 random_agent --display
```

## Autoplaying multiple games

There is some randomness affecting the outcome of the game from the initial layout and agent logic. Use the `--autoplay` flag to run $n$ games sequentially, where $n$ can be set using `--autoplay_runs`. The default is 100, and will be used for the final player vs. player run.

```bash
python simulator.py --player_1 random_agent --player_2 random_agent --autoplay
```

During autoplay, boards are drawn randomly from `--board_roster_dir` for each iteration.

**Notes**

- Not all agents support autoplay (e.g. the human agent doesn't make sense this way). The variable `self.autoplay` in [Agent](agents/agent.py) can be set to `True` to allow the agent to be autoplayed. Typically this flag is set to false for a `human_agent`.
- UI display will be disabled in an autoplay.

## Full API

```bash
python simulator.py -h
usage: simulator.py [-h] [--player_1 PLAYER_1] [--player_2 PLAYER_2]
                    [--board_path BOARD_PATH] [--display]
                    [--display_delay DISPLAY_DELAY]

optional arguments:
  -h, --help            show this help message and exit
  --player_1 PLAYER_1
  --player_2 PLAYER_2
  --board_path BOARD_PATH
  --board_roster_dir BOARD_ROSTER_DIR
  --display
  --display_delay DISPLAY_DELAY
  --autoplay
  --autoplay_runs AUTOPLAY_RUNS
```

## License

[MIT](LICENSE)
