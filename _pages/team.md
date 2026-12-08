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
{% assign ms_students = students | where: "level", "ms" %}
{% assign other_students = students | where_exp: "s", "s.level != 'ms'" %}
{% assign collaborators = site.data.people | where: "group", "collaborator" %}
{% assign past_collaborators = site.data.people | where: "group", "past_collaborator" %}
{% assign alumni = site.data.people | where: "group", "alumni" %}

<h1 class="team-title">Team</h1>

{% for m in director %}
<div class="tm-director" markdown="0">
  {% if m.photo != nil and m.photo != "" %}<img class="tm-director-photo" src="{% include asset_url.html path=m.photo %}" alt="{{ m.name }}" />{% else %}<img class="tm-director-photo" src="{{ site.baseurl }}/images/teampic/placeholder.svg" alt="{{ m.name }}" />{% endif %}
  <div>
    <p class="tm-eyebrow">Director</p>
    <h3 class="tm-director-name">{{ m.name }}</h3>
    {% if m.role != nil and m.role != "" %}<p class="tm-director-role">{{ m.role }}</p>{% endif %}
    {% if m.website != nil and m.website != "" %}<a class="tm-link" href="{{ m.website }}">Home page</a>{% endif %}
  </div>
</div>
{% endfor %}

{% if phd.size > 0 %}
<h2 class="tm-h2">Ph.D. Students</h2>
<div class="tm-phd-grid" markdown="0">
{% for m in phd %}
  <div class="tm-phd">
    {% if m.photo != nil and m.photo != "" %}<img src="{% include asset_url.html path=m.photo %}" alt="{{ m.name }}" />{% else %}<div class="tm-phd-initials" aria-hidden="true">{% include initials.html name=m.name %}</div>{% endif %}
    <h3>{{ m.name }}</h3>
    {% if m.role != nil and m.role != "" %}<p>{{ m.role }}</p>{% endif %}
    {% if m.website != nil and m.website != "" %}<a class="tm-link" href="{{ m.website }}">Home page</a>{% endif %}
  </div>
{% endfor %}
</div>
{% endif %}

{% if students.size > 0 %}
<h2 class="tm-h2">Master's and Undergraduate Researchers</h2>
{% if ms_students.size > 0 %}
<h3 class="tm-h3">Master's Students</h3>
<div class="tm-student-grid" markdown="0">
{% for m in ms_students %}
  <div class="tm-student">
    {% if m.photo != nil and m.photo != "" %}<img class="tm-avatar" src="{% include asset_url.html path=m.photo %}" alt="{{ m.name }}" />{% else %}<div class="tm-avatar tm-initials tm-initials-{{ m.level }}" aria-hidden="true">{% include initials.html name=m.name %}</div>{% endif %}
    {% if m.level == "ms" %}<span class="tm-tag tm-tag-ms">Master's</span>{% elsif m.level == "ug" %}<span class="tm-tag tm-tag-ug">Undergrad</span>{% endif %}
    <p class="tm-student-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</p>
    {% if m.role != nil and m.role != "" %}<p class="tm-student-role">{{ m.role }}</p>{% endif %}
  </div>
{% endfor %}
</div>
{% endif %}
{% if other_students.size > 0 %}
<h3 class="tm-h3 tm-h3-gap">Undergraduate Students</h3>
<div class="tm-student-grid" markdown="0">
{% for m in other_students %}
  <div class="tm-student">
    {% if m.photo != nil and m.photo != "" %}<img class="tm-avatar" src="{% include asset_url.html path=m.photo %}" alt="{{ m.name }}" />{% else %}<div class="tm-avatar tm-initials tm-initials-{{ m.level }}" aria-hidden="true">{% include initials.html name=m.name %}</div>{% endif %}
    {% if m.level == "ms" %}<span class="tm-tag tm-tag-ms">Master's</span>{% elsif m.level == "ug" %}<span class="tm-tag tm-tag-ug">Undergrad</span>{% endif %}
    <p class="tm-student-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</p>
    {% if m.role != nil and m.role != "" %}<p class="tm-student-role">{{ m.role }}</p>{% endif %}
  </div>
{% endfor %}
</div>
{% endif %}
{% endif %}
    {% if m.level == "ms" %}<span class="tm-tag tm-tag-ms">Master's</span>{% elsif m.level == "ug" %}<span class="tm-tag tm-tag-ug">Undergrad</span>{% endif %}
    <p class="tm-student-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</p>
    {% if m.role != nil and m.role != "" %}<p class="tm-student-role">{{ m.role }}</p>{% endif %}
  </div>
{% endfor %}
</div>
{% endif %}

{% if collaborators.size > 0 or past_collaborators.size > 0 %}
<h2 class="tm-h2">Collaborators</h2>
{% if collaborators.size > 0 %}
<h3 class="tm-h3">Active</h3>
<div class="tm-collab-grid" markdown="0">
{% for m in collaborators %}
  <div class="tm-collab"><p class="tm-student-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</p>{% if m.role != nil and m.role != "" %}<p class="tm-student-role">{{ m.role }}</p>{% endif %}</div>
{% endfor %}
</div>
{% endif %}
{% if past_collaborators.size > 0 %}
<h3 class="tm-h3">Past</h3>
<div class="tm-collab-grid tm-collab-past" markdown="0">
{% for m in past_collaborators %}
  <div class="tm-collab"><p class="tm-student-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</p>{% if m.role != nil and m.role != "" %}<p class="tm-student-role">{{ m.role }}</p>{% endif %}</div>
{% endfor %}
</div>
{% endif %}
{% endif %}

{% if alumni.size > 0 %}
<h2 class="tm-h2">Alumni <span class="tm-count">{{ alumni.size }} past members</span></h2>
<div class="tm-alumni" markdown="0">
{% for m in alumni %}
  <p class="tm-alum"><span class="tm-alum-name">{% if m.website != nil and m.website != "" %}<a href="{{ m.website }}">{{ m.name }}</a>{% else %}{{ m.name }}{% endif %}</span>{% if m.role != nil and m.role != "" %}<br/><span class="tm-alum-role">{{ m.role }}</span>{% endif %}{% if m.now != nil and m.now != "" %}<br/><span class="tm-alum-now">Now: {{ m.now }}</span>{% endif %}</p>
{% endfor %}
</div>
{% endif %}
