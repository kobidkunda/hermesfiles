# Hermes systemd user service

## Install the unit
mkdir -p ~/.config/systemd/user
cp /home/biolastic/hermes/runtime/systemd/hermes.service ~/.config/systemd/user/hermes.service
systemctl --user daemon-reload
systemctl --user enable hermes.service
systemctl --user start hermes.service

## Verify
systemctl --user status hermes.service --no-pager
/home/biolastic/hermes/bin/hermes status
/home/biolastic/hermes/bin/hermes logs

## Default interactive behavior
Typing `hermes` in an interactive terminal starts the service if needed and opens the terminal TUI.
