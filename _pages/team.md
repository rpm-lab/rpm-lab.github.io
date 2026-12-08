---
title: "RPM Lab - Team"
layout: team
excerpt: "RPM Lab: Team members"
sitemap: false
permalink: /team/
---
{% comment %}Content comes from _data/people.csv, which is synced from the "People" tab of the lab spreadsheet.{% endcomment %}
{% assign director = site.data.people | where: "group", "director" %}
{% assign phd = site.data.people | where: "group", "phd" %}
{% assign students = site.data.people | where: "group", "student" %}
{% assign collaborators = site.data.people | where: "group", "collaborator" %}
{% assign alumni = site.data.people | where: "group", "alumni" %}

## Group Members

{% if director.size > 0 %}
### Director
{% include team_cards.html members=director %}
{% endif %}

{% if phd.size > 0 %}
### Ph.D. Students
{% include team_cards.html members=phd %}
{% endif %}

{% if students.size > 0 %}
### Master and Bachelor Students
<ul class="simple-list onecol-inline" markdown="0">
{% for member in students %}
  <li>
    <span class="student-name">{{ member.name }}</span>
    {% if member.role != nil and member.role != "" %}<span class="student-info">{{ member.role | strip_html }}</span>{% endif %}
  </li>
{% endfor %}
</ul>
{% endif %}

{% if collaborators.size > 0 %}
### External Collaborators
{% include name_list.html members=collaborators %}
{% endif %}

{% if alumni.size > 0 %}
## Alumni
{% include name_list.html members=alumni %}
{% endif %}
