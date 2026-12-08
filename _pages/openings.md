---
title: "RPM Lab - Vacancies"
layout: textlay
excerpt: "Openings"
sitemap: false
permalink: /vacancies
---
{% comment %}Positions come from _data/positions.csv, which is synced from the "Positions" tab of the lab spreadsheet.{% endcomment %}

## Open positions

**We are always looking to work with talented students and researchers all around the world from diverse backgrounds. Please read further and see if any of these categories fit the role you are looking to apply for.**

{% for p in site.data.positions %}
<h3>{{ p.title }}{% if p.apply_link != nil and p.apply_link != "" %} (<a href="{{ p.apply_link }}">apply here</a>){% endif %}</h3>

{{ p.description | markdownify }}
{% endfor %}

{% if site.data.positions.size == 0 %}
There are no open positions right now. Please check back later.
{% endif %}
