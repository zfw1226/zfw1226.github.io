---
permalink: /publications/
title: "Publications"
excerpt: "Publications by Fangwei Zhong, filterable by research area and publication year."
author_profile: true
---

{% capture bibliography %}{% include_relative includes/pub.md %}{% endcapture %}
{% for image in site.data.publication_images %}
{% capture optimized_image %}{% include publication-image.html image=image %}{% endcapture %}
{% assign single_src = "src='" | append: image.source | append: "'" %}
{% assign double_src = 'src="' | append: image.source | append: '"' %}
{% assign alternate_tag = image.original_tag | replace: single_src, double_src %}
{% assign bibliography = bibliography | replace: image.original_tag, optimized_image | replace: alternate_tag, optimized_image %}
{% endfor %}
{% assign image_root = '/images/' | relative_url %}
{% assign image_src = "src='" | append: image_root %}
{% assign image_src_double = 'src="' | append: image_root %}
{{ bibliography | replace: "src='images/", image_src | replace: 'src="images/', image_src_double }}
