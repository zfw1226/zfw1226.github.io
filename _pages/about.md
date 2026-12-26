---
permalink: /
title: ""
excerpt: ""
author_profile: true
redirect_from: 
  - /about/
  - /about.html
---

{% if site.google_scholar_stats_use_cdn %}
{% assign gsDataBaseUrl = "https://cdn.jsdelivr.net/gh/" | append: site.repository | append: "@" %}
{% else %}
{% assign gsDataBaseUrl = "https://raw.githubusercontent.com/" | append: site.repository | append: "/" %}
{% endif %}
{% assign url = gsDataBaseUrl | append: "google-scholar-stats/gs_data_shieldsio.json" %}

<span class='anchor' id='about-me'></span>

I am an Associate Professor at the School of Artificial Intelligence, Beijing Normal University.

<p class="research-motto">From human cognition to AI, and back.</p>

My research focuses on **embodied AI** and **cognition-inspired agents** with physical and social common sense. I also develop simulation environments and tools for training and evaluating AI agents, including [UnrealZoo](https://unrealzoo.site/) and [UnrealCV](https://unrealcv.org/).

At the intersection of **AI, psychology, and education**, I explore how insights into human cognition can inspire more capable AI, and how AI can, in turn, better support human learning, creativity, and well-being.

Previously, I was a Boya Postdoctoral Fellow at Peking University, working with [Prof. Song-Chun Zhu](https://zhusongchun.net/). I received my Ph.D. in Computer Science from Peking University under the supervision of [Prof. Yizhou Wang](https://cfcs.pku.edu.cn/wangyizhou/#../../../english/index.htm).

{% include_relative includes/news.md %}

{% include selected-works.html %}

{% include_relative includes/honers.md %}

{% include_relative includes/others.md %}