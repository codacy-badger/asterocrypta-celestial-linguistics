---
layout: default
title: Home
---

# Asterocrypta Celestial Linguistics

{{ site.description }}

## Recommendations

{% assign items = site.data.recommendations | default: empty %}
{% if items.size == 0 %}
No recommendations yet.
{% else %}
{% for rec in items %}
- **{{ rec.title }}**{% if rec.url %} — [{{ rec.url }}]({{ rec.url }}){% endif %}
  {% if rec.reason %}
  - {{ rec.reason }}
  {% endif %}
{% endfor %}
{% endif %}

