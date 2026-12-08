---
permalink: /publications/
title: "Publications"
excerpt: "Publications by Fangwei Zhong, filterable by research area and publication year."
author_profile: true
---

{% capture bibliography %}{% include_relative includes/pub.md %}{% endcapture %}
{% assign image_root = '/images/' | relative_url %}
{% assign image_src = "src='" | append: image_root %}
{% assign image_src_double = 'src="' | append: image_root %}
{{ bibliography | replace: "src='images/", image_src | replace: 'src="images/', image_src_double }}
