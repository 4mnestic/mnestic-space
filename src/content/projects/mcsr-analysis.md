---
title: "mcsr ranked matchmaking"
description: "Is the matchmaking working in MCSR Ranked, a 1v1 ladder where two players race to beat Minecraft on the same seed? I pulled 80,161 Season 11 matches from its API and analyzed them in SQL. The game never publishes its win predictions, but every match moves 40 rating points, so the point changes reveal them. They miss real results by just 0.6 points on average, and the type of seed doesn't change who wins, so no seed needs removing. Both findings hold up in Season 7 too. The chart replays Season 11 as the matches came in."
tags: ["sql", "duckdb", "python", "statistics"]
date: "2026-11-20"
visual: "mcsr"
github: "https://github.com/4mnestic/mcsr-analysis"
---
