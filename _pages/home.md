---
title: "RPM Lab - Home"
layout: homelay
excerpt: "RPM Lab at the University of Minnesota - Twin cities."
sitemap: false
permalink: /
---

Welcome to the **R**obotics: **P**erception and **M**anipulation (**RPM**) Lab at the [University of Minnesota - Twin Cities](https://twin-cities.umn.edu/).

{% comment %}Carousel photos come from _data/carousel.csv, which is synced from the "Carousel" tab of the lab spreadsheet.{% endcomment %}
<div markdown="0" id="carousel" class="carousel slide" data-ride="carousel" data-interval="5000" data-pause="hover" >
    <ol class="carousel-indicators">
    {% for pic in site.data.carousel %}
        <li data-target="#carousel" data-slide-to="{{ forloop.index0 }}"{% if forloop.first %} class="active"{% endif %}></li>
    {% endfor %}
    </ol>
    <div class="carousel-inner" markdown="0">
    {% for pic in site.data.carousel %}
        <div class="item{% if forloop.first %} active{% endif %}">
            <img src="{% include asset_url.html path=pic.image %}" alt="{% if pic.caption != nil and pic.caption != "" %}{{ pic.caption | escape }}{% else %}Slide {{ forloop.index }}{% endif %}" />
            {% if pic.caption != nil and pic.caption != "" %}<div class="carousel-caption">{{ pic.caption }}</div>{% endif %}
        </div>
    {% endfor %}
    </div>
  <a class="left carousel-control" href="#carousel" role="button" data-slide="prev">
    <span class="glyphicon glyphicon-chevron-left" aria-hidden="true"></span>
    <span class="sr-only">Previous</span>
  </a>
  <a class="right carousel-control" href="#carousel" role="button" data-slide="next">
    <span class="glyphicon glyphicon-chevron-right" aria-hidden="true"></span>
    <span class="sr-only">Next</span>
  </a>
</div>

We focus on addressing the fundamental question of _**“What should/does/can a physical object in our environment mean to a robot?”**_ thus leading to the following research questions.
- _How can a robot perceive and reason about objects in the human environment?_
- _How can a robot interact with these objects?_
- _How can a robot compose its interactive skills into performing meaningful tasks?_
- _How can a robot learn to do all of the above toward seamless interaction and task execution?_

We are interested in application domains (healthcare, climate change, agriculture, etc.) where our research solutions can make a huge impact. 

**We are  looking for passionate new students to join the team** [(more info)]({{ site.url }}{{ site.baseurl }}/vacancies) **!**

<iframe width="560" height="315" src="https://www.youtube.com/embed/videoseries?si=HLXzsobvgO2kZWnN&amp;list=PLTsIawN-nKXLhZiJB8Ry0LDiD4CObrAZk" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>
