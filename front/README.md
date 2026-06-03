# Тактичний довідник — Frontend

React SPA для перегляду тем тактичної підготовки з інтерактивними схемами.

## Стек

| Технологія | Версія | Призначення |
|---|---|---|
| React | 19 | UI |
| TypeScript | 4.9 | типізація |
| React Router | v7 | маршрутизація |
| TanStack Query | v5 | серверний стан, кешування |
| axios | 1.x | HTTP клієнт |
| React Flow | 11 | інтерактивні схеми |
| Tailwind CSS | 3 | стилі |

## Запуск

```bash
npm install
npm start   # http://localhost:3000
```

## Конфіг

| Змінна | Опис | Значення за замовчуванням |
|---|---|---|
| `REACT_APP_API_URL` | URL бекенду | `http://localhost:8001` |

Файл `.env` вже присутній у репозиторії з дефолтним значенням. Для зміни хосту бекенду відредагуй `.env`.

## Структура

```
src/
├── app/
│   ├── App.tsx              # провайдери: QueryClient, BrowserRouter
│   ├── Layout.tsx           # Navbar + <Outlet>
│   ├── Navbar.tsx           # шапка з навігацією
│   └── router.tsx           # маршрути + ProtectedRoute
├── features/
│   ├── auth/
│   │   ├── LoginPage.tsx
│   │   └── authApi.ts
│   ├── topics/
│   │   ├── TopicListPage.tsx     # список тем з фільтром по категорії
│   │   ├── TopicDetailPage.tsx   # деталь теми + схеми + вкладення
│   │   ├── TopicCard.tsx
│   │   └── topicsApi.ts
│   ├── schemes/
│   │   ├── SchemeViewer.tsx      # React Flow канвас
│   │   ├── CustomNode.tsx        # кастомний вузол (unit/position/action/area)
│   │   ├── NodePanel.tsx         # панель з описом при кліку на вузол
│   │   └── schemesApi.ts
│   ├── terms/
│   │   ├── TermSearchPage.tsx    # пошук з debounce
│   │   └── termsApi.ts
│   └── admin/
│       ├── AdminTopicForm.tsx        # створення / редагування теми
│       ├── AdminSchemeUpload.tsx     # завантаження JSON схеми
│       ├── AdminAttachmentUpload.tsx # завантаження файлів
│       └── AdminTermsPage.tsx        # CRUD термінів
├── shared/
│   ├── components/ui/   # Button, Input, Badge, Spinner
│   ├── hooks/           # useAuth, useDebounce
│   ├── lib/             # axios.ts, queryClient.ts, cn.ts
│   └── types.ts         # всі TypeScript інтерфейси
└── pages/
    └── NotFoundPage.tsx
```

## Маршрути

| URL | Компонент | Доступ |
|---|---|---|
| `/login` | `LoginPage` | публічний |
| `/` | `TopicListPage` | публічний |
| `/topics/:id` | `TopicDetailPage` | публічний |
| `/terms` | `TermSearchPage` | публічний |
| `/admin/topics/new` | `AdminTopicForm` | admin |
| `/admin/topics/:id/edit` | `AdminTopicForm` | admin |
| `/admin/topics/:id/schemes` | `AdminSchemeUpload` | admin |
| `/admin/topics/:id/attachments` | `AdminAttachmentUpload` | admin |
| `/admin/terms` | `AdminTermsPage` | admin |

## Query keys

```ts
['topics', 'categories']   // список категорій (GET /topics/categories)
['topics', category]        // список тем, фільтр опціональний
['topic', id]               // деталь теми
['scheme', id]              // схема з nodes_data
['terms', query]            // пошук термінів
['me']                      // поточний користувач
```

## Дизайн

Колірна система базується на офіційному бренд-буку ЗСУ.
Палітра, типи вузлів, семантика кольорів — [DESIGN_SPEC.md](DESIGN_SPEC.md).
