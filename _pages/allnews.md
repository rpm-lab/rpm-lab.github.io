---
title: "News"
layout: textlay
excerpt: "RPM Lab at the University of Minnesota"
sitemap: false
permalink: /allnews.html
---
{% comment %}Content comes from _data/news.csv, which is synced from the "News" tab of the lab spreadsheet.{% endcomment %}

# News

{% for article in site.data.news %}
<p><b>{{ article.date | date: "%d. %b %Y" }}</b></p>
<p>{{ article.headline | markdownify | remove: "<p>" | remove: "</p>" }}</p>
{% endfor %}
