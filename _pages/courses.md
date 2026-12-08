---
title: "RPM Lab - Courses"
layout: gridlay
excerpt: "RPM Lab -- Courses."
sitemap: false
permalink: /courses/
---
{% comment %}Content comes from _data/courses.csv, which is synced from the "Courses" tab of the lab spreadsheet.{% endcomment %}

## Courses

<ul markdown="0">
{% for c in site.data.courses %}
  {% capture label %}{% if c.code != nil and c.code != "" %}{{ c.code }} - {% endif %}{{ c.title }}{% endcapture %}
  <li>{% if c.term != nil and c.term != "" %}{{ c.term }} - {% endif %}{% if c.url != nil and c.url != "" %}<a href="{{ c.url }}">{{ label }}</a>{% else %}{{ label }}{% endif %}</li>
{% endfor %}
</ul>
