# Design Specification — Тактичний довідник ЗСУ

Фронтенд-дизайн базується на офіційному керівництві з використання
графічного стилю Збройних Сил України (бренд-бук ЗСУ, 180 стор.).

---

## 1. Кольорова палітра

### Основні кольори бренд-буку ЗСУ

| Назва | Hex | RGB | Призначення в UI |
|---|---|---|---|
| «Мундир» | `#4D4634` | 77 70 52 | Header, Navbar, primary buttons, активні елементи |
| «Золото» | `#F39200` | 243 146 0 | Accent: CTA-кнопки, badges, hover, underline, іконки |
| «Грозове небо» | `#293757` | 41 55 87 | Вторинні dark-елементи, схеми (вузол type=unit) |
| «Сталь» | `#707276` | 112 114 118 | Muted text, placeholder, disabled стани |
| «Ескадра» | `#111224` | 17 18 36 | Темний фон для hero або схем на темному тлі |
| «Морська хвиля» | `#035C6B` | 3 92 107 | Вузол type=area, secondary info badges |
| «Степ» | `#6A653A` | 106 101 58 | Category badge «Тактика», вузол type=action |
| «Марун» | `#671318` | 103 19 24 | Вузол type=position, destructive actions (delete) |
| «Олива» | `#444A38` | 68 74 56 | Footer background, secondary dark surface |

### Нейтральні кольори (розширення системи для UI)

| Назва | Hex | Призначення |
|---|---|---|
| Background | `#F7F6F2` | Фон сторінок (теплий off-white, натякає на «паперову» текстуру) |
| Surface | `#FFFFFF` | Картки, модалі, panels |
| Surface-muted | `#EFEDE7` | Hover-стан карток, input background |
| Border | `#E0DDD5` | Рамки карток, input, dividers |
| Text-primary | `#1C1A14` | Основний текст (тепло-чорний, узгоджений з Мундиром) |
| Text-secondary | `#5C5A52` | Підписи, мета-інформація |
| Text-muted | `#9B9890` | Placeholder, disabled |

### Правила використання кольорів з бренд-буку

- **Мундир** — основний колір всіх видів і Сил без власної схеми; найчастіше виступає background header/navbar
- **Золото** (#F39200) — допоміжний акцентний колір; йде поруч з Мундиром як CTA і focus-індикатор
- Тризуб на темному фоні — **золотий** (`#F39200`); на білому — темний (`#4D4634`)
- Забороняється використовувати Золото як фон цілих секцій (лише акцент)
- Колір тексту на Мундирі — **тільки білий**

---

## 2. Типографіка

### Шрифти бренд-буку

| Шрифт | Призначення | Накреслення |
|---|---|---|
| **UAF Sans** | Базовий шрифт ЗСУ | Regular, Medium, Semibold, Bold |
| **Volja** | Церемоніальний (нагороди, грамоти) | Regular, Black |
| **UAF Sans Name Tape** | Нейтлеп (нашивки) | — |

### Веб-еквіваленти (UAF Sans недоступний у Google Fonts)

| Роль | Google Font | Параметри |
|---|---|---|
| Body, UI | **Inter** | weight 400/500/600/700 |
| Headings | **Inter** | weight 700/800, letter-spacing tight |
| Категорія / Badge | **Inter** | weight 600, uppercase, tracking-wide |

**Import:**
```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
```

### Ієрархія розмірів

| Рівень | Розмір | Вага | Використання |
|---|---|---|---|
| Display | 36–48px | 800 | Hero заголовки |
| H1 | 28–32px | 700 | Назви сторінок |
| H2 | 22–24px | 700 | Секції |
| H3 | 18–20px | 600 | Картки, підзаголовки |
| Body | 15–16px | 400 | Основний текст |
| Small | 13–14px | 400/500 | Мета, підписи |
| Label | 11–12px | 600 | Badges, категорії (uppercase) |

---

## 3. Компоненти інтерфейсу

### 3.1 Navbar

```
┌──────────────────────────────────────────────────────────────┐
│  Ш  Тактичний довідник       [Теми] [Терміни]    [Вийти]    │
│  bg: #4D4634 (Мундир), text: white, accent: #F39200         │
└──────────────────────────────────────────────────────────────┘
```

- Background: `#4D4634`
- Logo: тризуб золотий (`#F39200`) + назва white/600
- Active link: золоте підкреслення (`#F39200`)
- Mobile: burger-меню зі slide-down drawer
- Admin-badge: маленький золотий chip "ADMIN"

### 3.2 Button

| Варіант | Bg | Text | Border | Hover |
|---|---|---|---|---|
| Primary | `#4D4634` | white | — | `#3A3428` (темніший Мундир) |
| Accent | `#F39200` | `#1C1A14` | — | `#D97E00` |
| Outline | transparent | `#4D4634` | `#4D4634` | bg `#EFEDE7` |
| Ghost | transparent | `#5C5A52` | — | bg `#EFEDE7` |
| Danger | `#671318` | white | — | `#52100F` |

- Border-radius: `4px` (строго, по-військовому; не округлений)
- Height: 36px (sm), 40px (md), 44px (lg)
- Font: Inter 600, 14px

### 3.3 Card (TopicCard)

```
┌─────────────────────────────┐
│  [cover image або placeholder] │  height: 160px, object-fit: cover
│  bg: #EFEDE7 (якщо немає image) │
├─────────────────────────────┤
│  ТАКТИКА              ← badge │  #F39200 bg, #1C1A14 text, 11px/600/uppercase
│  Назва теми           ← h3   │  18px/700, #1C1A14
│  Підопис опис...      ← p    │  14px/400, #5C5A52, 2 рядки max
├─────────────────────────────┤
│  3 схеми                    │  12px, #9B9890
└─────────────────────────────┘
```

- Border: 1px `#E0DDD5`
- Border-radius: `4px`
- Shadow: `0 1px 3px rgba(77,70,52,0.08)` (теплий)
- Hover: `box-shadow: 0 4px 12px rgba(77,70,52,0.15)`, translate-y -2px
- Transition: 200ms ease

### 3.4 Badge / Chip

| Тип | Bg | Text | Використання |
|---|---|---|---|
| Category | `#F39200` | `#1C1A14` | Категорія теми |
| Admin | `#4D4634` | white | Admin-роль у navbar |
| Count | `#EFEDE7` | `#5C5A52` | Кількість схем/термінів |
| Node type | per type | white | Тип вузла у схемі |

- Border-radius: `3px`
- Padding: 2px 8px
- Font: 11px/600/uppercase/tracking-wider

### 3.5 Input / Search

- Background: white
- Border: 1px `#E0DDD5`
- Border-radius: `4px`
- Focus: border `#4D4634`, ring `rgba(77,70,52,0.15)`
- Placeholder: `#9B9890`
- Icon: пошукова лупа у `#9B9890`, при фокусі `#4D4634`

### 3.6 Spinner / Loading

- Колір: `#F39200` (золото)
- Розмір: 24px (inline), 40px (page loader)
- Overlay для page: `rgba(247,246,242,0.8)`

---

## 4. Кольори вузлів схем (React Flow)

Узгоджені з бренд-буком ЗСУ:

| Тип | Hex | Назва | Іконка |
|---|---|---|---|
| `unit` | `#293757` | Грозове небо | 👥 |
| `position` | `#671318` | Марун | 📍 |
| `action` | `#F39200` | Золото | ⚡ |
| `area` | `#035C6B` | Морська хвиля | 🗺️ |

CustomNode:
- Border-radius: `4px`
- Text: white (для unit/position/area), `#1C1A14` (для action/gold)
- Min-width: 140px
- Font: 13px/600/Inter

NodePanel (права панель):
- Background: white
- Border-left: 3px `#4D4634`
- Width: 280px (desktop), full-width sheet (mobile)
- Badge типу — відповідний колір вузла

---

## 5. Сторінки та layout

### 5.1 Загальний layout

```
┌─────────────────── Navbar (64px, bg: Мундир) ────────────────┐
│                                                               │
│  ┌──────────────── Main content ────────────────────────┐    │
│  │  max-width: 1200px, padding: 24px (mobile: 16px)     │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                               │
└─────────────────── Footer (bg: #444A38/Олива) ───────────────┘
```

### 5.2 TopicListPage

```
[Navbar]
Hero-strip: bg Мундир, 80px, "Тактичний довідник" + Тризуб
─────────────────────────────────────────────
  [Фільтр категорій: таб-бар]
  [Кнопка "Новий термін пошуку →"]
─────────────────────────────────────────────
  Grid карток: 1 col (mobile) / 2 col (tablet) / 3 col (desktop)
  [+ Нова тема] — тільки admin, Accent button, sticky top-right
```

### 5.3 TopicDetailPage

```
[Navbar]
┌── Hero (cover image або gradient Мундир→Олива, height 240px) ─┐
│  Категорія badge + Назва (h1/white) + meta                    │
└───────────────────────────────────────────────────────────────┘
  ┌─── Основний текст ────┐ ┌─── Sidebar ──────────────────┐
  │  Опис теми            │ │  Схеми (список кнопок)       │
  │                       │ │  Вкладення (список файлів)   │
  │  Терміни: N           │ │  Admin actions               │
  └───────────────────────┘ └──────────────────────────────┘
```
Mobile: все в одну колонку, схеми після тексту.

### 5.4 SchemeViewer

```
┌──────────── SchemeViewer (full-width, height 600px) ──────────┐
│  ┌──── Toolbar ─────────────────────────────────────────┐     │
│  │  [Назва схеми]   [Fit view]  [↑↓ controls]           │     │
│  └──────────────────────────────────────────────────────┘     │
│  ┌────────── ReactFlow canvas ──────┐ ┌─── NodePanel ───┐     │
│  │                                  │ │  × Закрити      │     │
│  │  вузли + з'єднання               │ │  BADGE TYPE     │     │
│  │                                  │ │  Назва вузла    │     │
│  │                                  │ │  Опис...        │     │
│  └──────────────────────────────────┘ └─────────────────┘     │
│  bg: #F7F6F2, grid: rgba(77,70,52,0.05)                       │
└───────────────────────────────────────────────────────────────┘
```

### 5.5 LoginPage

```
Повноекранний, bg: #4D4634 (Мундир)
Центральна карта (white, max-width: 400px, border-radius: 4px):
  Тризуб (золотий, 48px) + заголовок
  Email input
  Password input
  [Увійти] button (Accent/gold)
  Помилка під кнопкою (red text)
```

### 5.6 TermSearchPage

```
[Navbar]
  [Пошук: input з іконкою] ← sticky top при скролі
  ─────────────────────
  List результатів (не grid):
  ┌─────────────────────────────────────────────────┐
  │  Термін                               [До теми →]│
  │  Визначення тексту...                            │
  └─────────────────────────────────────────────────┘
```

### 5.7 Admin форми

- Форма на окремій сторінці, max-width: 640px, centered
- Breadcrumb: "Теми / Редагувати"
- Textarea для опису: min-height 120px
- JSON-upload схеми: drag-and-drop зона (border dashed `#4D4634`)
- Preview вузлів у таблиці після парсингу

---

## 6. Адаптивність (Breakpoints — Tailwind defaults)

| Breakpoint | px | Поведінка |
|---|---|---|
| mobile | < 640px | 1 колонка, burger navbar, NodePanel = bottom sheet |
| sm | 640–768px | 2 колонки grid |
| md | 768–1024px | 2 колонки + sidebar |
| lg | ≥ 1024px | 3 колонки grid, повний layout |

---

## 7. Іконографія

- Бібліотека: **lucide-react** (легка, tree-shakeable)
- Стиль: stroke, 1.5px weight (відповідає чіткому military стилю)
- Розмір: 16px (inline), 20px (button), 24px (standalone)
- Тризуб у navbar/логотипі: **SVG-компонент** `<Tryzub />` з `fill="currentColor"` — кольором керує Tailwind

### SVG тризуб — `src/shared/components/Tryzub.tsx`

```tsx
export const Tryzub = ({ className = 'w-6 h-6' }: { className?: string }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 24" fill="currentColor" className={className} aria-hidden="true">
    <path d="M10 0H8.5v3.8C6.5 4.5 5 6.4 5 8.6V5H3.5v3.6c0 3.2 2.3 5.8 5.3 6.4V19H7v-1.5H5.5V21h9v-3.5H13V19h-1.8v-4c3-.6 5.3-3.2 5.3-6.4V5H15v3.6c0-2.2-1.5-4.1-3.5-4.8V0H10z" />
  </svg>
)
```

**Правила брендбуку (стор. 21–25):**
- Фон Мундир `#4D4634` (navbar) → тризуб **золотий** `text-gold` (`#F39200`)
- Фон білий / світлий → тризуб **Мундир** `text-mundyr` (`#4D4634`)
- Заборонено: золотий тризуб на золотому тлі, темний на темному

**Використовувані іконки:**
| Іконка | Компонент |
|---|---|
| `Search` | TermSearchPage, Navbar |
| `LogOut` | Navbar |
| `Plus` | Admin кнопки |
| `Edit` | TopicDetailPage admin |
| `Trash2` | Delete actions |
| `Upload` | File upload |
| `FileText` | Attachment list |
| `ChevronRight` | До теми, навігація |
| `X` | Закрити NodePanel, модалі |
| `Map` | Схеми section |
| `BookOpen` | Терміни section |
| `Layers` | Категорії |
| `Shield` | Загальна іконка теми (placeholder) |

---

## 8. Анімації та переходи

- Всі hover-переходи: `transition: all 200ms ease`
- Картки: `transform: translateY(-2px)` при hover
- NodePanel: slide-in справа `translateX(0)` від `translateX(100%)`
- Page loading: fade-in `opacity 0→1`, 150ms
- Skeleton loaders: пульсація `animate-pulse` з bg `#EFEDE7`
- Заборона: немає bounce, wiggle, та інших «ігрових» анімацій — стиль строгий

---

## 9. Tailwind CSS токени (tailwind.config.js)

```js
colors: {
  mundyr: { DEFAULT: '#4D4634', dark: '#3A3428', light: '#6B6050' },
  gold:   { DEFAULT: '#F39200', dark: '#D97E00', light: '#FDB84D' },
  sky:    '#293757',
  steel:  '#707276',
  escadra:'#111224',
  wave:   '#035C6B',
  step:   '#6A653A',
  marun:  '#671318',
  oliva:  '#444A38',
  // UI neutrals
  surface: '#FFFFFF',
  bg:      '#F7F6F2',
  'bg-muted': '#EFEDE7',
  border:  '#E0DDD5',
  'text-primary':   '#1C1A14',
  'text-secondary': '#5C5A52',
  'text-muted':     '#9B9890',
}
```

---

## 10. Що НЕ використовуємо (з бренд-буку — заборони)

- Не міняємо кольори тризуба в логотипі (золотий на темному, темний на білому)
- Не використовуємо Volja для UI-тексту (тільки для декоративних заголовків якщо потрібно)
- Не додаємо надмірних тіней, gradient-blob, glassmorphism
- Не використовуємо яскраві кольори не з палітри (рожевий, фіолетовий, яскраво-зелений)
- Не заокруглюємо кути більше `8px` (military стиль — прямокутний)
- Не використовуємо cursive / decorative шрифти

---

## 11. Приклад колірної схеми сторінки

```
Page bg:          #F7F6F2  ← Теплий off-white
Navbar:           #4D4634  ← Мундир
Navbar text:      #FFFFFF
Navbar accent:    #F39200  ← Золото (active link, hover)
Card border:      #E0DDD5
Card bg:          #FFFFFF
Category badge:   #F39200 bg + #1C1A14 text
Primary button:   #4D4634 bg + #FFFFFF text
Accent button:    #F39200 bg + #1C1A14 text
Footer:           #444A38  ← Олива
Footer text:      rgba(255,255,255,0.75)
```
