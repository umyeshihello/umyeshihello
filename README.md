<!--
  hey, you're reading the source. nice.
  almost everything below is redrawn by a robot (.github/workflows/alive.yml) every hour.
  the sky follows the real clock, the moon is the real moon, and the cells never stop living.
-->

<p align="center">
  <img src="assets/sky.svg" alt="an animated sky that matches the current hour and moon phase" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-alive-39c5bb?style=for-the-badge&logo=githubactions&logoColor=white" />
  <img src="https://img.shields.io/badge/heartbeat-hourly-ff6fae?style=for-the-badge&logo=clockify&logoColor=white" />
  <img src="https://img.shields.io/badge/bugs-actually_features-9b5de5?style=for-the-badge&logo=bugatti&logoColor=white" />
  <img src="https://img.shields.io/badge/rewritten_in_rust-twice-dea584?style=for-the-badge&logo=rust&logoColor=white" />
  <img src="https://img.shields.io/badge/coffee-%E2%88%9E-fee440?style=for-the-badge&logo=buymeacoffee&logoColor=black" />
</p>

<!--STATS:start-->
<p align=center><code>💓 heartbeat #219</code> · <code>🧬 generation 3,504</code> · <code>🌕 waning gibbous</code> · <code>🎨 2 pixels painted by strangers</code> · <code>🏙️ 322 contributions</code></p>
<!--STATS:end-->

<!--FORTUNE:start-->
<p align=center><sub><i>🥠 “git commit -m 'final' && git commit -m 'final2' && git commit -m 'ok actually final'”</i></sub></p>
<!--FORTUNE:end-->

<img src="assets/wave.svg" width="100%" />

## 🌌 this README is alive

most profile READMEs are posters. this one is more like a terrarium. a GitHub Action wakes up every hour and:

- 🌗 **paints the sky** from the actual UTC hour: sunrise, noon, golden hour, dusk, night. the moon's phase is calculated from real orbital math
- 🧬 **advances a Game of Life** by 16 generations and saves the colony to disk, so it keeps evolving between visits. if it dies or gets stuck in a loop, it records an extinction and starts over
- 🏙️ **builds a city out of commits**: one tower per week of the past year, and the busy days get lit windows
- 🥠 **cracks open a new fortune**
- 📜 **writes a line in its log** so you can see it's been here

<details>
<summary><b>🔧 how the machine works</b> (click)</summary>
<br>

```mermaid
flowchart LR
    C((⏰ cron<br/>every hour)) --> A[alive.py]
    I((🎨 someone opens<br/>a paint issue)) --> P[canvas.py]
    A -->|clock + moon math| S[🌌 sky.svg]
    A -->|B3/S23 rules| L[🧬 life.svg]
    A -->|contribution graph| T[🏙️ city.svg]
    A -->|repo languages| G[📊 langs.svg]
    A --> R[📝 README.md]
    P --> K[🖼️ canvas.svg]
    P -->|replies + closes| I
    S & L & T & G & R & K --> B[(🤖 commit + push)]
```

pure python standard library, no dependencies, no third-party stat services. every image in this file is an SVG generated from scratch.

</details>

<br>

<p align="center"><img src="assets/life.svg" alt="Conway's Game of Life, still running" /></p>
<p align="center"><img src="assets/city.svg" alt="a night city where each tower is a week of commits" /></p>
<p align="center"><img src="assets/langs.svg" alt="language breakdown" /></p>

<img src="assets/wave.svg" width="100%" />

## 🛠️ things i've made

<!--PROJECTS:start-->
<table><tr><td width="50%" valign="top"><h3>🦀 <a href="../../../cubism-browser">cubism-browser</a></h3><sub>A web browser where every tab is a cube planet and every link rolls it over an edge</sub><br><br><code>Rust</code> &nbsp;⭐ 0</td><td width="50%" valign="top"><h3>🐍 <a href="../../../counting-bot">counting-bot</a></h3><sub>Discord counting bot where Python and bash programs can count, each in its own Firecracker microVM</sub><br><br><code>Python</code> &nbsp;⭐ 0</td></tr><tr><td width="50%" valign="top"><h3>⚙️ <a href="../../../basalt-windows">basalt-windows</a></h3><sub>Unofficial daily Windows x64 builds of basalt. Release titles are upstream commit hashes.</sub><br><br><code>C++</code> &nbsp;⭐ 0</td><td width="50%" valign="top"><h3>🦀 <a href="../../../squishy-merge">squishy-merge</a></h3><sub>🫧 An ultra-squishy soft-body merge game for Android. Written in Rust, zero images, zero sound files, zero ads.</sub><br><br><code>Rust</code> &nbsp;⭐ 0</td></tr><tr><td width="50%" valign="top"><h3>✨ <a href="../../../bs-ml">bs-ml</a></h3><sub><i>a mystery. the README is in the code.</i></sub><br><br><code>JavaScript</code> &nbsp;⭐ 0</td><td width="50%" valign="top"><h3>🐍 <a href="../../../bs-ml-training">bs-ml-training</a></h3><sub>Beat Saber mapper: PyTorch architectures, training, evaluation, model checkpoints and ONNX export. No map or audio datasets.</sub><br><br><code>Python</code> &nbsp;⭐ 0</td></tr></table>
<!--PROJECTS:end-->

<img src="assets/wave.svg" width="100%" />

## 🎨 the people's canvas

this one's yours. **anyone can place a pixel.** open an issue titled `paint X Y COLOUR` and a robot will paint it, reply to you, and close the issue. about a minute later it shows up here.

<p align="center"><img src="assets/canvas.svg" alt="a shared pixel canvas anyone can paint" /></p>

<p align="center">
  <a href="../../issues/new?title=paint+16+8+teal&body=change+the+numbers+and+colour+in+the+title,+then+hit+submit+%E2%9C%A8"><img src="https://img.shields.io/badge/%F0%9F%8E%A8_place_a_pixel-39c5bb?style=for-the-badge" /></a>
  <a href="../../issues/new?title=paint+0+0+pink&body=change+the+numbers+and+colour+in+the+title,+then+hit+submit+%E2%9C%A8"><img src="https://img.shields.io/badge/%F0%9F%92%97_go_pink-ff6fae?style=for-the-badge" /></a>
  <a href="../../issues/new?title=paint+31+15+black&body=black+erases+a+pixel.+change+the+coordinates+in+the+title,+then+submit."><img src="https://img.shields.io/badge/%F0%9F%A7%BD_erase_one-30363d?style=for-the-badge" /></a>
</p>

<p align="center"><sub>x: <code>0–31</code> · y: <code>0–15</code> · colours: <code>teal</code> <code>pink</code> <code>purple</code> <code>yellow</code> <code>blue</code> <code>mint</code> <code>red</code> <code>orange</code> <code>white</code> <code>black</code> (erases)</sub></p>

<img src="assets/wave.svg" width="100%" />

## 📜 the robot's diary

<!--LOG:start-->
```ansi
2026-12-28 07:07 UTC │ 🌅 sunrise      │ gen   3,504 │ pop  129 │ moon  82%
2026-12-28 06:33 UTC │ 🌅 sunrise      │ gen   3,488 │ pop  139 │ moon  82%
2026-12-28 06:07 UTC │ 🌅 sunrise      │ gen   3,472 │ pop  139 │ moon  83%
2026-12-28 05:07 UTC │ 🌅 sunrise      │ gen   3,456 │ pop  204 │ moon  83%
2026-12-28 04:07 UTC │ 🌙 deep night   │ gen   3,440 │ pop  395 │ moon  83%
2026-12-28 03:07 UTC │ 🌙 deep night   │ gen   3,424 │ pop   40 │ moon  84%  │ 💥 extinction! reseeded
```
<!--LOG:end-->

<details>
<summary><sub>🥚 do not open</sub></summary>
<br>

```
          /\_/\        you opened it.
         ( o.o )
          > ^ <        well, now that you're here:
         /     \       the sky banner knows what time it is,
        (|     |)      the moon in it is the real moon tonight,
         \_____/       and somewhere in the life grid there might be a glider
            U          crawling diagonally forever.

                       go look for it. it's 16 frames long.
```

</details>

<p align="center">
  <img src="assets/wave.svg" width="100%" /><br>
  <sub>built by robots, for humans · nothing here is static except this line</sub>
</p>
