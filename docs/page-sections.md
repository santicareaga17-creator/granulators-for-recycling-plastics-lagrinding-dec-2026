# Page sections

The [page](https://la-grinding-granulators.vercel.app/granulators-for-recycling-plastic/) from top to bottom. Search the name in [`build.py`](../build.py), or the class in [`granulators.css`](../site/assets/css/granulators.css).

| Section | In `build.py` | CSS class | Images |
|---|---|---|---|
| Header and slide-out menu | `src/lagrinding-shell.json` | lagrinding.com theme | [logos](../site/assets/logos/), [flaticons](../site/assets/icons-and-ui/flaticons/) |
| Hero banner | `hero()` | `.gr-hero` | [hero](../site/assets/home-banners/hero/) |
| Express Delivery 2-Day | `EXPRESS` | `.hd-express` | [express-delivery](../site/assets/home-banners/express-delivery/) |
| OEM Compatible | `STRIP`, `oem()` | `.hd-oem` | [support](../site/assets/icons-and-ui/support/) |
| Left menu | `side()`, `GROUPS` | `.hd-side` | - |
| Offers carousel | `PROMO`, `off()`, `visit()` | `.hd-promo` | [promo-carousel](../site/assets/home-banners/promo-carousel/) |
| Not sure which part fits? | end of `PROMO` | `.hd-ask` | [help-banners](../site/assets/home-banners/help-banners/) |
| Two blue Technical Data banners | `tech_banner()`, `TECH_PAGE` | `.hd-ask--tech` | [technical-data](../site/assets/home-banners/technical-data/) |
| Shop by Industry | `INDUSTRIES`, `INDUSTRY` | `.gr-ind` | [industry-cards](../site/assets/products/industry-cards/) |
| Shop Parts by Brand | `brands` | `.hd-c` | [products](../site/assets/products/) |
| Knives, Screens & Services | `CARDS`, `ocard()` | `.hd-c--q`, `.hd-tech` | [category-cards](../site/assets/products/category-cards/) |
| Shop by Category | `kinds` | `.hd-c--s` | [products](../site/assets/products/) |
| Reviews | `REVIEWS`, `review()` | `.hd-rev` | [support](../site/assets/icons-and-ui/support/) |
| All Granulator Knives, All Screens, All Shredders | `SECTIONS`, `section()`, `card()` | `.hd-list`, `.hd-p` | [products](../site/assets/products/) |
| Technical Data | `FAMILIES`, `family()`, `models()`, `drawing()` | `.gr-technical`, `.td-*` | [technical](../site/assets/technical/), [pieces](../site/assets/products/pieces/) |
| Find Your Machine | `machines`, `maker()` | `.hd-knives` | - |
| Have a question? | `CONTACT` | `.gr-contact` | [contact](../site/assets/home-banners/contact/) |
| FAQs | `FAQ`, `src/faq.json` | `.gr-faq` | - |
| Locations, photo strip, footer and pop-ups | `src/lagrinding-shell.json` | lagrinding.com theme | [lagrinding-pages](../site/assets/reused/lagrinding-pages/) |

The Granulators Request pop-up is `src/granulators-form.html`.

## On phones

- Shop by Industry is a swipe carousel. So is Technical Data, on phones and on computers.
- Each product list shows 8 products or less, then **Show more**.
- The left menu opens from the **Categories & Filters** button.

## How the filters work

Each product card has these attributes. The left menu compares them.

| Left menu group | Attribute | In `products.json` |
|---|---|---|
| Categories | `data-c` | `category` |
| Compatible Machine | `data-h` | `machine` |
| Compatible Machine Models | `data-o` | `models` |
| Industry | `data-i` | `industry` |
| Brand | `data-b` | `machine` |
| Product Type | `data-t` | `type` |

To link to a filtered list, add the attribute and value: `data-set="h:Cumberland"`.
