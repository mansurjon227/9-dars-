# 9-DARS: Portfolio saytini Django'ga bog'lash

**Maqsad:** tayyor frontend shablonni (HTML/CSS/JS) Django loyihasiga joylash, uni
**Jinja (Django Template Language)** yordamida "tiriltirish", Loyihalar va Xizmatlarni bazadan
chiqarish va "Bog'lanish" formasidagi xabarlarni bazaga yozish.

**Papkalar:**
- `9-dars-shablon/` — talaba shu yerda ishlaydi. Django loyihasi va `main` ilovasi yaratilgan,
  tayyor dizayn esa `frontend/` papkasida (hali Django'ga ulanmagan).
- `9-dars-yechim/` — tayyor javob (ustoz uchun).

**Yakuniy natija:**

```
9-dars-shablon/
├── config/            settings.py, urls.py
├── main/              models.py, views.py, admin.py
├── templates/         index.html (+ base.html, partials/ — 16-qadam)
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/profile.jpg
├── media/             admin'dan yuklangan rasmlar (o'zi paydo bo'ladi)
└── manage.py
```

---

## 0-qadam. Loyihani ishga tushirish

```bash
cd 9-dars-shablon
python -m venv venv
```

Windows: `venv\Scripts\activate`  |  Mac/Linux: `source venv/bin/activate`

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

✅ **Tekshiruv:** `http://127.0.0.1:8000/` da Django'ning "raketa" sahifasi chiqadi.

---

## 1-qadam. Ilovani va templates papkasini ulash

`config/settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    ...
    'django.contrib.staticfiles',

    'main',            # <-- bizning ilova
]
```

```python
TEMPLATES = [
    {
        ...
        'DIRS': [BASE_DIR / 'templates'],     # <-- bo'sh [] edi
        ...
    },
]
```

⚠️ `'main'` ni yozmasangiz, 8-qadamdagi `makemigrations` "No changes detected" deydi.

---

## 2-qadam. Papkalar joylashuvi

Django HTML'ni bir joyda, CSS/JS/rasmlarni boshqa joyda ko'rishni yaxshi ko'radi.

1. Loyiha ildizida (`manage.py` yonida) `templates` va `static` papkalarini yarating.
2. Fayllarni ko'chiring:

| `frontend/` dagi fayl | Yangi joyi |
|---|---|
| `index.html` | `templates/index.html` |
| `style.css` | `static/css/style.css` |
| `script.js` | `static/js/script.js` |
| `images/profile.jpg` | `static/images/profile.jpg` |

⚠️ Papka nomi aynan **`templates`** va **`static`** — `template` yoki `statics` emas!

---

## 3-qadam. Static va Media sozlamalari

`config/settings.py` ning pastidagi `STATIC_URL` qatorini quyidagiga almashtiring:

```python
STATIC_URL = 'static/'                      # brauzerdagi manzil: /static/...
STATICFILES_DIRS = [BASE_DIR / 'static']    # CSS, JS, rasmlar turgan papka
STATIC_ROOT = BASE_DIR / 'staticfiles'      # faqat deploy (collectstatic) uchun

# Media files (admin orqali yuklanadigan rasmlar)
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

> ⚠️ **Muhim farq.** Darsdagi slaydda `STATIC_ROOT = os.path.join(BASE_DIR, 'static')` yozilgan.
> `runserver` bilan ishlaganda Django CSS'ni **`STATIC_ROOT` dan emas, `STATICFILES_DIRS` dan** oladi.
> Faqat `STATIC_ROOT` yozilsa, `/static/css/style.css` **404** beradi, sayt dizaynsiz qoladi
> (tekshirib ko'rilgan). Shuning uchun:
> - `static/` papkasi → `STATICFILES_DIRS` ga yoziladi;
> - `STATIC_ROOT` boshqa nomli papka bo'lishi shart (`staticfiles`). Ikkalasi bir xil bo'lsa,
>   server ishga tushmaydi: `(staticfiles.E002) The STATICFILES_DIRS setting should not contain the STATIC_ROOT setting`.
>
> `os.path.join(BASE_DIR, 'media')` va `BASE_DIR / 'media'` — bir xil narsa. Ikkinchisi zamonaviyroq,
> u uchun `import os` kerak emas.

---

## 4-qadam. View va URL

`main/views.py`:

```python
from django.views.generic import TemplateView


class IndexView(TemplateView):
    template_name = 'index.html'
```

`config/urls.py`:

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from main.views import IndexView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', IndexView.as_view(), name='index'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

`+ static(...)` qatori admin orqali yuklangan rasmlarni brauzerda ko'rsatishga ruxsat beradi
(faqat `DEBUG = True` paytida ishlaydi).

---

## 5-qadam. MUAMMO: sayt "sinib" qoldi 🤔

`runserver` qilib `http://127.0.0.1:8000/` ni oching.

✅ **Kutilgan holat:** matnlar chiqadi, lekin **dizayn (CSS) yo'q**, tungi rejim tugmasi va yozuv animatsiyasi
ishlamaydi.

**Sababi:** HTML'da fayllar eski usulda ulangan: `<link href="style.css">`.
Brauzer `http://127.0.0.1:8000/style.css` ni so'raydi — bunday manzil yo'q.
Django'ga "faylni **static** papkasidan ol" deb aniq aytish kerak. Bu ishni **Jinja** bajaradi.

> Terminalga qarang: `"GET /style.css HTTP/1.1" 404` — mana shu xato.

---

## 6-qadam. Jinja bilan tuzatish — `{% load static %}` va `{% static %}`

**1-QOIDA:** `templates/index.html` ning **eng birinchi qatoriga** yozing:

```html
{% load static %}
<!DOCTYPE html>
```

**2-QOIDA:** har bir CSS, JS va rasm manzili `{% static '...' %}` ichiga olinadi:

```html
<!-- XATO -->
<link rel="stylesheet" href="style.css" />
<script src="script.js" defer></script>

<!-- TO'G'RI -->
<link rel="stylesheet" href="{% static 'css/style.css' %}" />
<script src="{% static 'js/script.js' %}" defer></script>
```

Hero rasmini (`unsplash.com` manzilli `<img>`) o'zimiznikiga almashtiring:

```html
<img src="{% static 'images/profile.jpg' %}" alt="Azizbek Dasturchi" />
```

⚠️ **Ko'p uchraydigan xatolar:**

| Xato | Natija |
|---|---|
| `{% load static %}` yozilmagan | `TemplateSyntaxError: Invalid block tag 'static'. Did you forget to register or load this tag?` |
| `{% static 'static/css/style.css' %}` | `/static/static/css/...` → 404. Yo'l `static/` papkasining **ichidan** yoziladi |
| `{% static "css/style.css" %}` ni tashqi qo'shtirnoqsiz yozish: `href={% static ... %}` | Ishlaydi, lekin noto'g'ri odat. Doim `href="{% static '...' %}"` |
| `href="{% static 'css/style.css' %}` — qo'shtirnoq yopilmagan | Butun sahifa buziladi |

✅ **Tekshiruv:** sahifani yangilang (`Ctrl+F5`): dizayn, rasm, tungi rejim, yozuv animatsiyasi ishlaydi.
Terminalda `/static/css/style.css` uchun `200` ko'rinadi.

---

## 7-qadam. MUSTAQIL ISH: shablonni o'zingizniki qiling (statik)

`templates/index.html` va static fayllarda:

- [ ] **Shaxsiy ma'lumot:** "Azizbek" o'rniga ismingiz (3 joyda: hero, alt, "Men haqimda" kartasi),
      yo'nalishingiz, tajriba, manzil, email va o'zingiz haqingizdagi 2 abzats.
- [ ] **O'z rasmingiz:** rasmingizni `static/images/` ga joylang (masalan `men.jpg`) va
      `{% static 'images/men.jpg' %}` qilib o'zgartiring.
- [ ] **Yozuv animatsiyasi:** `static/js/script.js` dagi `textArray` ichidagi kasblarni o'zgartiring.
- [ ] **Tarmoqlar:** footer'dagi `your_username` larni o'z Telegram / GitHub / LinkedIn manzilingizga almashtiring.
      "Bog'lanish" qismidagi telefon, email, Telegram'ni ham.
- [ ] **Ranglar:** `static/css/style.css` ning tepasida `--primary-color`, `--primary-hover` va
      `--primary-rgb` ni o'zgartiring (masalan ko'k: `#3b82f6`, `#2563eb`, `59, 130, 246`).
      Tungi rejim uchun `[data-theme="dark"]` ichida ham.

> 💡 CSS o'zgarmayaptimi? Brauzer eski faylni eslab qolgan — `Ctrl+F5` bosing.

---

## 8-qadam. `Project` modeli (Loyihalar)

`main/models.py`:

```python
from django.db import models


class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='projects/', blank=True)
    tags = models.CharField(max_length=200, blank=True, help_text="Vergul bilan: HTML5, CSS3, JavaScript")
    demo_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)

    def tag_list(self):
        """'HTML5, CSS3, JS' -> ['HTML5', 'CSS3', 'JS']"""
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    def __str__(self):
        return self.title
```

`main/admin.py`:

```python
from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'tags')
```

```bash
python manage.py makemigrations
python manage.py migrate
```

Admin panelga kirib, **kamida 3 ta loyiha** qo'shing (bittasini rasmsiz, bittasini `tags` siz qoldiring —
keyingi qadamda `{% if %}` ishlashini tekshiramiz).

⚠️ `ImageField` uchun **Pillow** kerak. `Cannot use ImageField because Pillow is not installed` chiqsa:
`pip install Pillow`.

---

## 9-qadam. View'da loyihalarni contextga solish

```python
from django.views.generic import TemplateView

from .models import Project


class IndexView(TemplateView):
    template_name = 'index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects'] = Project.objects.all()
        return context
```

---

## 10-qadam. Loyihalarni `{% for %}` bilan chiqarish

`index.html` da `<div class="projects-grid reveal">` ichida 3 ta `<article class="project-card">` bor.

1. **Bittasini** qoldiring, qolgan 2 tasini o'chiring.
2. Uni sikl ichiga oling va qotib qolgan matnlarni o'zgaruvchilarga almashtiring:

```html
<div class="projects-grid reveal">
  {% for project in projects %}
  <article class="project-card">
    <div class="project-img">
      {% if project.image %}
        <img src="{{ project.image.url }}" alt="{{ project.title }}" />
      {% else %}
        <!-- bu yerda qoldirgan kartangizdagi <svg>...</svg> turadi -->
      {% endif %}
    </div>

    <div class="project-content">
      <h3 class="project-title">{{ project.title }}</h3>
      <p class="project-desc">{{ project.description|truncatewords:25 }}</p>

      {% if project.tag_list %}
      <div class="project-tech">
        {% for tag in project.tag_list %}
          <span class="tech-tag">{{ tag }}</span>
        {% endfor %}
      </div>
      {% endif %}

      <div class="project-links">
        {% if project.demo_url %}<a href="{{ project.demo_url }}" target="_blank" rel="noopener noreferrer">Demo</a>{% endif %}
        {% if project.github_url %}<a href="{{ project.github_url }}" target="_blank" rel="noopener noreferrer">Github</a>{% endif %}
      </div>
    </div>
  </article>
  {% empty %}
  <p class="section-subtitle">Hozircha loyiha qo'shilmagan.</p>
  {% endfor %}
</div>
```

3. Sarlavha ostidagi matnga loyihalar sonini qo'shing:

```html
<p class="section-subtitle reveal">So'nggi bajargan ishlarim ({{ projects|length }} ta)</p>
```

4. Yuklangan rasm kartaga chiroyli joylashishi uchun `static/css/style.css` ning **oxiriga** qo'shing:

```css
.project-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
```

💡 **Bu yerda Jinja'ning 4 ta kuchi bor:**
- `{% for %}` ichida yana `{% for %}` (**ichma-ich sikl**) — teglar uchun;
- `project.tag_list` — model **metodini** chaqirish (Jinja'da **qavssiz** yoziladi!);
- `{% if %}` — rasm/havola yo'q bo'lsa, xato o'rniga boshqa narsa chiqadi;
- `|truncatewords:25`, `|length` — **filtrlar**.

⚠️ **Xatolar:**
- `{{ project.tag_list() }}` — qavs bilan yozsangiz `TemplateSyntaxError`. Django'da **qavssiz**!
- `{% if project.image %}` siz rasmsiz loyihada `ValueError: The 'image' attribute has no file associated with it`.
- `{% endfor %}` yoki `{% endif %}` esdan chiqsa — `TemplateSyntaxError: Unclosed tag`.

✅ **Tekshiruv:** admin'dagi loyihalar chiqadi; rasmsizida ikonka, tag'sizida tag qatori yo'q,
havolasi yo'qda "Demo/Github" ko'rinmaydi. Admin'da 4-loyihani qo'shing — soni `(4 ta)` bo'ladi.

---

## 11-qadam. MUSTAQIL ISH: Xizmatlar (Service)

Loyihalarda qilgan ishni xizmatlar uchun **o'zingiz** bajaring. Yo'l-yo'riq:

**1. Model** (`main/models.py`):

```python
class Service(models.Model):
    ICON_CHOICES = [
        ('layers', 'Qatlamlar (Landing page)'),
        ('pen', 'Qalam (Dizayn)'),
        ('mobile', 'Telefon (Responsive)'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default='layers')

    def __str__(self):
        return self.title
```

**2. Admin** — `Service` ni ro'yxatdan o'tkazing, `makemigrations` + `migrate`, 3 ta xizmat qo'shing
(har biriga boshqa ikonka tanlang).

**3. View** — `context['services'] = Service.objects.all()` (importga `Service` ni qo'shing!).

**4. HTML** — `services-grid` ichida bitta kartani qoldirib, sikl yozing. Ikonkani `{% if %}` /
`{% elif %}` / `{% else %}` bilan tanlang:

```html
{% for service in services %}
<article class="service-card">
  <div class="service-icon">
    {% if service.icon == 'pen' %}
      <!-- 2-kartadagi (qalam) <svg> -->
    {% elif service.icon == 'mobile' %}
      <!-- 3-kartadagi (telefon) <svg> -->
    {% else %}
      <!-- 1-kartadagi (qatlamlar) <svg> -->
    {% endif %}
  </div>
  <h3 class="service-title">{{ service.title }}</h3>
  <p class="service-desc">{{ service.description }}</p>
</article>
{% empty %}
<p class="section-subtitle">Hozircha xizmat qo'shilmagan.</p>
{% endfor %}
```

> 💡 SVG'larni o'chirishdan **oldin** 3 ta kartadagi `<svg>...</svg>` larni nusxalab oling!

⚠️ `{% if service.icon = 'pen' %}` (bitta `=`) — xato. Taqqoslash **`==`**, atrofida **bo'sh joy** shart.

✅ **Tekshiruv:** 3 ta xizmat 3 xil ikonka bilan chiqadi. Admin'da ikonkani o'zgartirsangiz, saytda ham o'zgaradi.

---

## 12-qadam. `Contact` modeli (Bog'lanish xabarlari)

```python
class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} — {self.email}'
```

Admin:

```python
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'created_at')
    readonly_fields = ('created_at',)
```

`makemigrations` + `migrate` qiling.

---

## 13-qadam. Formani serverga yuboriladigan qilish

**1. HTML** — `index.html` dagi forma teglarini o'zgartiring:

```html
<form id="contact-form" class="contact-form" method="POST" action="{% url 'index' %}">
  {% csrf_token %}
  ...
```

- `method="POST"` — ma'lumot serverga jo'natiladi;
- `{% csrf_token %}` — **xavfsizlik uchun shart!** Busiz Django **403 Forbidden (CSRF verification failed)** qaytaradi;
- `input` va `textarea` larning `name="name"`, `name="email"`, `name="message"` atributlari bor — **o'zgartirmang**,
  view aynan shu nomlar bilan o'qiydi.

**2. JavaScript tuzog'i 🪤** — `static/js/script.js` dagi `initContactForm` funksiyasi formani
`event.preventDefault()` bilan **to'xtatib qo'yadi**: "Xabar yuborildi" yozuvi chiqadi, lekin
**hech narsa serverga bormaydi!** Funksiyani shunday qiling:

```js
  function initContactForm() {
    // Django bilan ishlaganda forma serverga (POST) yuborilishi kerak.
    // Shuning uchun bu yerda event.preventDefault() ishlatilmaydi.
  }
```

**3.** Formadagi eski xabar blokini o'chiring (keyingi qadamda Django xabari keladi):

```html
<div id="success-message" class="form-message">
  Xabaringiz muvaffaqiyatli yuborildi! ...
</div>
```

---

## 14-qadam. View'da POST'ni ushlash

`main/views.py` to'liq ko'rinishi:

```python
from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import TemplateView

from .models import Contact, Project, Service


class IndexView(TemplateView):
    template_name = 'index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects'] = Project.objects.all()
        context['services'] = Service.objects.all()
        return context

    def post(self, request, *args, **kwargs):
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and message:
            Contact.objects.create(name=name, email=email, message=message)
            messages.success(request, "Xabaringiz yuborildi! Tez orada bog'lanaman.")
        else:
            messages.error(request, "Iltimos, barcha maydonlarni to'ldiring.")

        # Sahifani yangilaganda forma qayta yuborilmasligi uchun redirect
        return redirect('/#contact')
```

⚠️ **Xatolar:**
- `post` metodi bo'lmasa — `405 Method Not Allowed`.
- `request.POST['name']` — maydon kelmasa `MultiValueDictKeyError`. `.get('name', '')` xavfsizroq.
- `redirect` qilmasdan `render` qilsangiz, `F5` bosilganda xabar **ikki marta** yoziladi.

---

## 15-qadam. Xabarni foydalanuvchiga ko'rsatish

Formaning ichida, tugmadan keyin:

```html
{% for message in messages %}
  <div class="form-message show {{ message.tags }}">{{ message }}</div>
{% endfor %}
```

`static/css/style.css` oxiriga:

```css
.form-message.show {
  display: block;
}

.form-message.error {
  color: #ef4444;
  background-color: rgba(239, 68, 68, 0.1);
  border-color: #ef4444;
}
```

`{{ message.tags }}` o'rniga `success` yoki `error` yoziladi — shu sababli rangi o'zgaradi.

✅ **Tekshiruv:**
1. Formani to'ldirib yuboring → yashil xabar chiqadi, sahifa `#contact` ga qaytadi.
2. Admin → **Contacts** — xabaringiz bazada turibdi.
3. `F5` bosing — xabar **qayta yozilmaydi**, yashil yozuv yo'qoladi.

---

## 16-qadam. JINJA AMALIYOTI: sahifani qismlarga bo'lish

Katta saytda har bir sahifada header va footer takrorlanadi. Jinja buni bitta joyda saqlaydi.

**1.** `templates/partials/` papkasini yarating va ikki fayl oching:
- `partials/header.html` — `index.html` dagi `<header class="site-header"> ... </header>` ni **ko'chirib** o'tkazing;
- `partials/footer.html` — `<footer> ... </footer>` ni ko'chiring.

**2.** `templates/base.html` — umumiy qolip:

```html
{% load static %}
<!DOCTYPE html>
<html lang="uz" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{% block title %}Portfolio | Frontend Dasturchi{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'css/style.css' %}" />
  <script src="{% static 'js/script.js' %}" defer></script>
</head>
<body>
  <div class="body-bg-image"></div>

  {% include 'partials/header.html' %}

  <main>
    {% block content %}{% endblock %}
  </main>

  {% include 'partials/footer.html' %}
</body>
</html>
```

**3.** `index.html` endi faqat `<main>` ichidagi qismlardan iborat bo'ladi:

```html
{% extends 'base.html' %}
{% load static %}

{% block title %}Portfolio | Ismingiz{% endblock %}

{% block content %}
  <section id="home" class="hero"> ... </section>
  <section id="about"> ... </section>
  <section id="projects"> ... </section>
  <section id="services"> ... </section>
  <section id="contact"> ... </section>
{% endblock %}
```

**4.** Footer'dagi yilni JavaScript o'rniga Jinja bilan chiqaring:

```html
&copy; {% now "Y" %} Dasturchi. Barcha huquqlar himoyalangan.
```

⚠️ **Xatolar:**
- `{% extends %}` faylning **birinchi tegi** bo'lishi shart: `{% load static %}` undan **keyin** yoziladi.
  Aks holda: `TemplateSyntaxError: {% extends 'base.html' %} must be the first tag in the template`.
- `{% extends %}` ishlatilgan faylda `{% block %}` dan **tashqaridagi** HTML umuman chiqmaydi.
- `{% load static %}` har bir faylga **alohida** yoziladi — `base.html` dagisi `index.html` ga o'tmaydi.
  `index.html` da `{% static %}` bor (hero rasmi), shuning uchun u yerda ham kerak.

✅ **Tekshiruv:** sayt avvalgidek ko'rinadi, lekin `index.html` ancha qisqa bo'ldi.

---

# 📘 JINJA (Django Template Language) — to'liq qo'llanma

> **Jinja** — Frontend'ni Backend'ga bog'lab beruvchi ko'prik. Django oddiy HTML'ni oladi,
> ichidagi `{% %}` va `{{ }}` larni haqiqiy ma'lumotga almashtiradi va tayyor sahifani brauzerga yuboradi.
>
> 📝 Aniqroq aytganda, Django o'zining **DTL (Django Template Language)** tilini ishlatadi.
> U Jinja2'ga juda o'xshaydi, shuning uchun darsda "Jinja" deyiladi. Farqlari pastdagi jadvalda.

## Uch xil belgi

| Belgi | Nomi | Nima qiladi | Misol |
|---|---|---|---|
| `{{ ... }}` | O'zgaruvchi | Qiymatni ekranga chiqaradi | `{{ project.title }}` |
| `{% ... %}` | Teg (buyruq) | Mantiq: sikl, shart, fayl ulash | `{% for %}`, `{% if %}`, `{% static %}` |
| `{# ... #}` | Izoh | Brauzerga umuman bormaydi | `{# TODO: rasm qo'shish #}` |

## Bu darsdagi barcha teglar

| Teg | Vazifasi |
|---|---|
| `{% load static %}` | `static` tegini yoqadi (har bir faylda alohida) |
| `{% static 'css/style.css' %}` | `/static/css/style.css` manzilini yasaydi |
| `{% for x in list %} ... {% empty %} ... {% endfor %}` | Sikl; ro'yxat bo'sh bo'lsa `empty` qismi chiqadi |
| `{% if %} {% elif %} {% else %} {% endif %}` | Shart |
| `{% url 'index' %}` | `urls.py` dagi `name` bo'yicha manzil yasaydi |
| `{% csrf_token %}` | POST formani xavfsiz qiladi |
| `{% extends 'base.html' %}` | Boshqa qolipdan "meros" oladi |
| `{% block content %}{% endblock %}` | Meros olingan qolipdagi bo'sh joyni to'ldiradi |
| `{% include 'partials/header.html' %}` | Boshqa faylni shu joyga qo'yadi |
| `{% now "Y" %}` | Hozirgi yil (sana) |

## Foydali filtrlar (`|`)

| Filtr | Natija |
|---|---|
| `{{ projects\|length }}` | Ro'yxatdagi elementlar soni |
| `{{ text\|truncatewords:20 }}` | Birinchi 20 so'z + `…` |
| `{{ name\|upper }}` / `\|lower` / `\|title` | KATTA / kichik / Bosh Harf |
| `{{ value\|default:"Yo'q" }}` | Qiymat bo'sh bo'lsa `Yo'q` chiqadi |
| `{{ contact.created_at\|date:"d.m.Y H:i" }}` | Sanani formatlash: `21.12.2026 14:30` |
| `{{ text\|linebreaksbr }}` | Matndagi Enter'larni `<br>` ga aylantiradi |

## `forloop` — sikl ichidagi yordamchi

| O'zgaruvchi | Ma'nosi |
|---|---|
| `{{ forloop.counter }}` | 1 dan boshlab tartib raqami |
| `{{ forloop.counter0 }}` | 0 dan boshlab |
| `{% if forloop.first %}` | Birinchi aylanishmi? |
| `{% if forloop.last %}` | Oxirgi aylanishmi? |

## Django (DTL) va haqiqiy Jinja2 farqi

| Vazifa | Django (biz ishlatadigan) | Jinja2 |
|---|---|---|
| Metod chaqirish | `{{ project.tag_list }}` — **qavssiz** | `{{ project.tag_list() }}` |
| Sikl raqami | `{{ forloop.counter }}` | `{{ loop.index }}` |
| Static fayl | `{% load static %}` + `{% static '...' %}` | `{{ static('...') }}` |
| Bo'sh ro'yxat | `{% empty %}` | `{% else %}` |

⚠️ Internetdan kod ko'chirganda Jinja2 sintaksisi (`loop.index`, `()`) Django'da **xato beradi**!

## Jinja mashqlari (har biri 5–10 daqiqa)

Har birini `index.html` da bajaring va natijani brauzerda tekshiring.

- [ ] **J1.** Loyihalar kartasi sarlavhasidan oldin tartib raqami chiqsin: `1. E-commerce...`
      (maslahat: `forloop.counter`).
- [ ] **J2.** Faqat **birinchi** loyiha kartasiga `<span class="tech-tag">Yangi</span>` belgisi qo'shilsin
      (maslahat: `{% if forloop.first %}`).
- [ ] **J3.** Xizmat nomlari KATTA harfda chiqsin (maslahat: filtr).
- [ ] **J4.** Loyiha tavsifi 25 emas, **10 so'z** bilan qisqartirilsin.
- [ ] **J5.** "Xizmatlar" sarlavhasi ostida `Jami: 3 ta xizmat` deb son chiqsin.
- [ ] **J6.** Loyihada `github_url` bo'lmasa, havola o'rniga kulrang `Yopiq kod` yozuvi chiqsin
      (maslahat: `{% else %}`).
- [ ] **J7.** `{# ... #}` va `<!-- ... -->` farqini tekshiring: ikkalasiga ham matn yozing,
      sahifada `Ctrl+U` (manba kodi) bilan qarang. Qaysi biri ko'rinadi?
- [ ] **J8.** Ataylab `{% endfor %}` ni o'chirib, xato sahifasini o'qing. Django qaysi qatorni ko'rsatdi?
      Keyin qaytarib qo'ying.

---

# 🏠 UY ISHI — "6 ta ZIP" qoidasi

### 1. Qarab yozish — 3 marta (3 ta ZIP)
`9-dars-shablon` ning **toza nusxasidan** boshlab, 1–15-qadamlarni shu hujjatga qarab bajaring.
Har safar tugatgach loyihani ZIP qilib ustozga yuboring.

### 2. Qaramasdan yozish — 3 marta (3 ta ZIP)
Hech qanday slayd, hujjat yoki tayyor kodga **qaramasdan** butun jarayonni takrorlang.

> ZIP qilishdan oldin **`venv/`** va **`db.sqlite3`** ni qo'shmang. `media/` ni qoldirsangiz bo'ladi.

**Har bir ZIP uchun o'z-o'zini tekshirish:**

- [ ] `runserver` xatosiz ishga tushadi
- [ ] Dizayn, rasm, tungi rejim ishlaydi (static to'g'ri ulangan)
- [ ] Sayt **sizning** ismingiz, rasmingiz va rangingiz bilan
- [ ] Loyihalar admin'dan qo'shiladi va saytda chiqadi
- [ ] Xizmatlar admin'dan qo'shiladi, ikonkasi tanlanadi
- [ ] Forma xabari bazaga tushadi va yashil xabar chiqadi
- [ ] Bo'sh forma yuborilsa qizil xabar chiqadi

### 3. Qo'shimcha amaliy topshiriqlar (kuchli o'quvchilar uchun)

| # | Topshiriq | Nimani mashq qiladi |
|---|---|---|
| A1 | **Skill** modeli (`name`, `percent`) — "Men haqimda" qismida ko'nikmalar ro'yxati va foiz chizig'i: `style="width: {{ skill.percent }}%"` | Model + sikl + o'zgaruvchini CSS ichida ishlatish |
| A2 | **Profile** modeli (ism, kasb, bio, rasm, telefon, email, telegram) — hero va "Men haqimda" bazadan chiqsin. View'da `Profile.objects.first()` | Bitta obyektni chiqarish, `{% if profile %}` |
| A3 | Admin'da `Contact` uchun `search_fields = ('name', 'email')` va `list_filter = ('created_at',)` qo'shing | Admin sozlamalari |
| A4 | Loyihalarni oxirgi qo'shilgandan boshlab tartiblang: `Project.objects.order_by('-id')` | QuerySet |
| A5 | Faqat 6 ta loyiha chiqsin: `Project.objects.all()[:6]` | QuerySet kesish |
| A6 | Loyiha uchun alohida sahifa: `ProjectDetailView` + `path('project/<int:pk>/', ...)` + kartada `{% url 'project_detail' project.id %}` (8-dars bilan bog'liq) | DetailView, `{% url %}` |

---

## Tez-tez uchraydigan xatolar jadvali

| Belgi / xato matni | Sababi | Yechimi |
|---|---|---|
| Sayt dizaynsiz, terminalda `/style.css 404` | HTML'da `{% static %}` ishlatilmagan | 6-qadam |
| `/static/css/style.css 404` | `STATICFILES_DIRS` yozilmagan yoki papka noto'g'ri joyda | 3-qadam, `static/` `manage.py` yonida bo'lsin |
| `Invalid block tag 'static'` | `{% load static %}` yo'q | Fayl boshiga qo'shing |
| `TemplateDoesNotExist: index.html` | `DIRS` bo'sh yoki fayl `templates/` da emas | 1–2-qadam |
| `(staticfiles.E002) The STATICFILES_DIRS setting should not contain the STATIC_ROOT setting` | `STATIC_ROOT` va `STATICFILES_DIRS` bir xil papka | `STATIC_ROOT = BASE_DIR / 'staticfiles'` |
| `403 Forbidden — CSRF verification failed` | Formada `{% csrf_token %}` yo'q | 13-qadam |
| `405 Method Not Allowed` | View'da `post()` metodi yo'q | 14-qadam |
| Forma "yuborildi" deydi, lekin bazada yo'q | `script.js` dagi `preventDefault()` | 13-qadam, 2-band |
| `F5` bosilganda xabar ikki marta yoziladi | `post()` dan keyin `redirect` yo'q | 14-qadam |
| `ValueError: The 'image' attribute has no file` | Rasmsiz obyektda `.image.url` | `{% if project.image %}` |
| Admin'dagi rasm saytda singan | `urls.py` da `+ static(settings.MEDIA_URL, ...)` yo'q | 4-qadam |
| `no such table: main_project` | Migratsiya qilinmagan | `makemigrations` + `migrate` |
| `makemigrations` → `No changes detected` | `'main'` `INSTALLED_APPS` da yo'q | 1-qadam |
| `Could not parse the remainder: '()'` | Jinja'da metod qavs bilan chaqirilgan | `{{ project.tag_list }}` |
| CSS o'zgarmayapti | Brauzer keshi | `Ctrl+F5` |
