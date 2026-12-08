---
title: "RPM Lab - Publications"
layout: gridlay
excerpt: "RPM Lab -- Publications."
sitemap: false
permalink: /publications/
---
{% comment %}Content comes from _data/publications.csv, which is synced from the "Publications" tab of the lab spreadsheet.{% endcomment %}

{% assign by_year = site.data.publications | group_by: "year" %}
{% for group in by_year %}
### {{ group.name }}
<table class="pub-table" markdown="0">
{% for pub in group.items %}
<tr>
  <td class="pub-image">
    {% if pub.image != nil and pub.image != "" %}<img src="{% include asset_url.html path=pub.image %}" alt="{{ pub.title | escape }}" width="300" />{% endif %}
  </td>
  <td class="pub-text">
    {{ pub.authors }}<br/>
    <i>"{{ pub.title }},"</i><br/>
    <b>{{ pub.venue }}.</b><br/>
    {% if pub.bibtex != nil and pub.bibtex != "" %}[<a href="{% include asset_url.html path=pub.bibtex %}">Bibtex</a>] &nbsp;{% endif %}
    {% if pub.ieee != nil and pub.ieee != "" %}[<a href="{{ pub.ieee }}">IEEE</a>] &nbsp;{% endif %}
    {% if pub.arxiv != nil and pub.arxiv != "" %}[<a href="{{ pub.arxiv }}">Arxiv</a>] &nbsp;{% endif %}
    {% if pub.video != nil and pub.video != "" %}[<a href="{{ pub.video }}">Video</a>] &nbsp;{% endif %}
    {% if pub.project_page != nil and pub.project_page != "" %}[<a href="{{ pub.project_page }}">Project page</a>] &nbsp;{% endif %}
    {% if pub.code != nil and pub.code != "" %}[<a href="{{ pub.code }}">Code</a>] &nbsp;{% endif %}
  </td>
</tr>
{% endfor %}
</table>
{% endfor %}

### Full List of publications

Please refer to [Karthik Desingh's list of publications](https://karthikdesingh.com/#pubs) for publications before 2024.
