#!/bin/bash
# Instala um agendamento semanal (sábado 08:00) no Mac usando launchd. Desinstalar: launchctl unload ~/Library/LaunchAgents/br.antt.monitor.plist
REPO="$(cd "$(dirname "$0")/.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/br.antt.monitor.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>br.antt.monitor</string>
<key>ProgramArguments</key><array><string>/bin/bash</string><string>$REPO/pipeline/monitorar.sh</string></array>
<key>StartCalendarInterval</key><array><dict><key>Weekday</key><integer>6</integer><key>Hour</key><integer>8</integer><key>Minute</key><integer>0</integer></dict></array>
<key>StandardOutPath</key><string>$REPO/data/monitor.log</string><key>StandardErrorPath</key><string>$REPO/data/monitor.log</string>
</dict></plist>
EOF
launchctl unload "$PLIST" 2>/dev/null; launchctl load "$PLIST" && echo "Agendado: todo sábado 08:00 (o Mac precisa estar ligado/acordado). Log: $REPO/data/monitor.log"
