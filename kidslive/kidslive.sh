#!/usr/bin/env bash
# kidslive.sh — 24/7 YouTube live loop for Bobo & Friends and Little Leo's Farm Friends.
# Ubuntu 22.04/24.04 VPS. Run as root.
#
#   bash kidslive.sh install            # ffmpeg + fonts + services (once)
#   bash kidslive.sh key bobo           # paste the Bobo stream key (hidden input)
#   bash kidslive.sh key leo            # paste the Leo stream key
#   bash kidslive.sh build              # download episodes from Drive, build 16:9 loops
#   bash kidslive.sh start              # start both streams (auto-restart, survive reboot)
#   bash kidslive.sh status | stop | logs bobo
set -euo pipefail

BASE=/opt/kidslive
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
RTMP=rtmp://a.rtmp.youtube.com/live2

# Episodes on Google Drive (shared "anyone with the link"), in play order.
BOBO_IDS=(
  1447Og-UY9GGP8PXXRBXITCzktI9JE9FM   # Bobo Short (red)
  1owM1Fx-YDEFFgIf0obiedb4BNtkLYawh   # ZooBoo 01 cow
  1fdTbZUo9soVuPWxySrItYPO3fRDnKZcW   # Color Blue
  1aegTQY7rg0dlQuTCQ6BTCSAWDfu3zjv_   # ZooBoo 03 puppy
  1jnKCy2hBbgUEFYw1wWkOXH8NOklEiZWu   # Vehicles
  1IIIE3D1qWKCyDpCyIuUuWJjAnLG1tX6A   # ZooBoo 04 kitten
  1iyxk0SuJ9VlHPthrPYzO58zwaMXNYc1C   # Color Yellow
  1WO6stnURoBYSYf3-63lzzPjSgA6l_pU9   # ZooBoo 05 lamb
  1skeby-C3H_t0qNKLUIuJzh8Mxs6AcTz7   # ZooBoo 06 piggy
  14TsHIPeJU60WeiKzMie6RwuRdnxgRBhx   # Color Green
  1XJEAtI3BbIeV3b0qRRUEmu_ntl-Glw_-   # ZooBoo 07 pony
  1MyiIlJXnzwkOHvQEX0clmonOTXAhfIwY   # ZooBoo 08 hen
  11Zf12Ay2AhhB4mUzRvp3HWvo95JUf6xd   # Color Orange
  1wHXIEkultfPl2b9fwO_rBZzX4tfDiSj9   # ZooBoo 09 donkey
  1rplFuahNTK7g8wWRU1Ld2k8CVyIF4H5T   # ZooBoo 10 rooster
  1eCmJrW3gGaeHu6sStB5hNxmuUUz3QHfw   # Color Purple
  1AEQagtUuphPLTQ7qkkn3SGIzqQA6TMZc   # ZooBoo 11 goat
  1zs4zjdPulA-Zo7J0kPtNy_I-bZVUsvg-   # ZooBoo 12 owl
  10yaANHa5I7O0zoz6CIqTQUWPIiqmuh0q   # ZooBoo 13 goose
  1r9fb3ZbMCDtljBR3IFh_AVAeQzaVtrss   # ZooBoo 14 lion
  1pcJdcv6eZIU0sQGX1rDRBJDUeivduuY4   # ZooBoo 15 monkey
)
LEO_IDS=(
  1tuZubs2p6XVFG_Fi72D8vNW4k1PSYP6d   # 01 wake up
  1DLrw9EvSzspk04hwlPij5Ak6DQvhWfUi   # 02 brush teeth
  1qjoqkl84Qi_aDFSNF_3bxZxKlD4VGgaS   # 03 wash hands
  1x_6_pBO6T293yTEgjD68ZkNJWLRi_ORE   # 04 veggies
  1CnSS217W74N4RJGj2TnbKZvd58Pv3J4y   # 05 bath
  1kFX_U0Hbf52r2tuVVD3LZo4i7OHniHy0   # 07 drink water
  1B6kYzFwUDRN6ykSOYC6zSWrWkWIYT98C   # 08 tidy up
  1h4cv2l1Xw-zgDao39FSUCOz9HOT-Nf6r   # 09 please & thank you
  1tWx0HeKKwTkNjfRuoocgxkUMy1qLtIWl   # 10 get dressed
  1dr-9vCJ9a2OKdfD08XHYi9fQs3vwABNW   # 11 move and play
  1K0mKJ4RJ5hpfBPyYMSBI6DscPzMeiTxn   # 12 sharing
  1q8ZFHdt8sQSoUeq4TAupW8G3tId4Aam7   # 06 bedtime (last: calm ending of the loop)
)

title_of() { case "$1:$2" in bobo:1) echo "Bobo &";; bobo:2) echo "Friends";; leo:1) echo "Little Leo's";; leo:2) echo "Farm Friends";; esac; }
ids_of()   { case "$1" in bobo) printf '%s\n' "${BOBO_IDS[@]}";; leo) printf '%s\n' "${LEO_IDS[@]}";; esac; }

download() {  # id out
  local url="https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t"
  curl -fsSL --retry 4 --retry-delay 3 -o "$2.part" "$url"
  if ! ffprobe -v error "$2.part" >/dev/null 2>&1; then
    echo "  ! file $1 is not a video (not shared by link?)"; rm -f "$2.part"; return 1
  fi
  mv "$2.part" "$2"
}

to_169() {  # in out channel — vertical short -> 1920x1080 with blurred background + side text
  local in=$1 out=$2 ch=$3 t1 t2; t1=$BASE/$ch/t1.txt; t2=$BASE/$ch/t2.txt
  title_of "$ch" 1 > "$t1"; title_of "$ch" 2 > "$t2"
  local has_audio; has_audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$in" | head -1)
  local ain=(); local amap="0:a:0"
  if [ -z "$has_audio" ]; then ain=(-f lavfi -t 600 -i anullsrc=r=44100:cl=stereo); amap="1:a:0"; fi
  local vf="[0:v]fps=30,split[a][b];\
[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=28:2,eq=brightness=-0.06[bg];\
[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,\
drawtext=fontfile=$FONT:textfile=$t1:fontsize=62:fontcolor=white:borderw=6:bordercolor=0x2B3990:x=(w-608)/4-text_w/2:y=h/2-80,\
drawtext=fontfile=$FONT:textfile=$t2:fontsize=62:fontcolor=white:borderw=6:bordercolor=0x2B3990:x=(w-608)/4-text_w/2:y=h/2+10,\
drawtext=fontfile=$FONT:text='New episodes':fontsize=44:fontcolor=white:borderw=4:bordercolor=0xE5333F:x=w-(w-608)/4-text_w/2:y=h/2-80,\
drawtext=fontfile=$FONT:text='every day!':fontsize=44:fontcolor=white:borderw=4:bordercolor=0xE5333F:x=w-(w-608)/4-text_w/2:y=h/2-20,\
drawtext=fontfile=$FONT:text='SUBSCRIBE':fontsize=50:fontcolor=white:box=1:boxcolor=0xE5333F:boxborderw=18:x=w-(w-608)/4-text_w/2:y=h/2+70,\
format=yuv420p[v]"
  ffmpeg -nostdin -v error -y -i "$in" "${ain[@]}" -filter_complex "$vf" -map "[v]" -map "$amap" -shortest \
    -c:v libx264 -preset veryfast -b:v 4000k -maxrate 4500k -bufsize 9000k -g 60 -keyint_min 60 -sc_threshold 0 \
    -c:a aac -b:a 128k -ar 44100 -ac 2 -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
    -video_track_timescale 90000 -movflags +faststart "$out"
}

build_channel() {
  local ch=$1 dir=$BASE/$ch; mkdir -p "$dir/src" "$dir/seg"
  echo "== $ch: downloading"
  local n=0 list="$dir/list.txt"; : > "$list"
  while read -r id; do
    [ -z "$id" ] && continue; n=$((n+1)); local f; f=$(printf '%s/src/%02d_%s.mp4' "$dir" "$n" "$id")
    [ -s "$f" ] || download "$id" "$f" || continue
    local s; s=$(printf '%s/seg/%02d_%s.mp4' "$dir" "$n" "$id")
    if [ ! -s "$s" ]; then echo "  converting $(basename "$f")"; to_169 "$f" "$s" "$ch"; fi
    echo "file '$s'" >> "$list"
  done < <(ids_of "$ch")
  echo "== $ch: joining"
  ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$dir/loop.new.mp4"
  mv "$dir/loop.new.mp4" "$dir/loop.mp4"
  echo "== $ch: loop.mp4 ready, $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$dir/loop.mp4" | cut -d. -f1) s"
}

write_service() {
  cat > /etc/systemd/system/kidslive@.service <<'EOF'
[Unit]
Description=24/7 YouTube live loop (%i)
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/bin/bash -c 'exec ffmpeg -nostdin -loglevel warning -re -stream_loop -1 -i /opt/kidslive/%i/loop.mp4 -c copy -f flv "rtmp://a.rtmp.youtube.com/live2/$(cat /opt/kidslive/%i.key)"'
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
}

case "${1:-}" in
  install)
    apt-get update -y && apt-get install -y ffmpeg curl fonts-dejavu-core
    mkdir -p "$BASE"; write_service; echo "OK. Next: bash $0 key bobo / key leo, then build, then start." ;;
  key)
    ch=${2:?bobo or leo}; read -rsp "Paste the YouTube stream key for $ch: " k; echo
    umask 077; printf '%s' "$k" > "$BASE/$ch.key"; echo "Saved to $BASE/$ch.key" ;;
  build)
    for ch in ${2:-bobo leo}; do build_channel "$ch"; done
    for ch in ${2:-bobo leo}; do systemctl is-active --quiet "kidslive@$ch" && systemctl restart "kidslive@$ch" || true; done ;;
  start)
    for ch in ${2:-bobo leo}; do
      [ -s "$BASE/$ch.key" ] || { echo "No key for $ch: bash $0 key $ch"; continue; }
      [ -s "$BASE/$ch/loop.mp4" ] || { echo "No video for $ch: bash $0 build $ch"; continue; }
      systemctl enable --now "kidslive@$ch"; echo "$ch: streaming"
    done ;;
  stop)   for ch in ${2:-bobo leo}; do systemctl disable --now "kidslive@$ch" || true; done ;;
  status) systemctl --no-pager status kidslive@bobo kidslive@leo | grep -E "kidslive@|Active:" ;;
  logs)   journalctl -u "kidslive@${2:-bobo}" -n 50 --no-pager ;;
  *) sed -n 2,12p "$0" ;;
esac
