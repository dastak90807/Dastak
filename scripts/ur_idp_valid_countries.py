"""Urdu page: Pakistan International Driving License Valid Countries.

Called from scripts/build_urdu.py. The English page stays the single source for the
country checker rows (names, aliases and source links); only the labels are Urdu.
Island rules: no Islamabad / AJK / Sindh section (project rule, awaiting approval),
no fee tables, no fixed delivery days.
"""
import html
import os
import re

SLUG = "pakistan-international-driving-license-valid-countries"
IMG = "/assets/" + SLUG + "-dastak-90807"
OG = "/assets/" + SLUG + "-og.jpg?v=1"
EN_PATH = os.path.join("en", "guides", SLUG, "index.html")

HERO_ALT = ("پاکستانی مسافر سبز پاسپورٹ اور گاڑی کی چابیاں پکڑے دبئی کی عمارتوں کے سامنے، پاکستان انٹرنیشنل ڈرائیونگ لائسنس "
            "درست ممالک کی فہرست کا بینر، دستک 90807، پنجاب، پاکستان")
FIG_RULES_ALT = ("پاکستانی لائسنس اور IDP رکھنے والوں کے لیے وزیٹر ڈرائیونگ قواعد: سعودی عرب ایک سال، برطانیہ 12 ماہ، جاپان صرف جنیوا 1949 پرمٹ، "
                 "ملائیشیا 12 ماہ سے کم، نیوزی لینڈ 12 ماہ، 3 دسمبر 2026 کو جانچا گیا")
FIG_CHECK_ALT = ("بیرون ملک گاڑی کرائے پر لینے والے پاکستانی ڈرائیوروں کے لیے پانچ نکاتی چیک لسٹ: درست لائسنس اور IDP، سرکاری وزیٹر قواعد، "
                 "رینٹل اور انشورنس کی جانچ، عمر اور گاڑی کی کیٹیگری، کاغذی کاپیاں")

X = 'target="_blank" rel="noopener noreferrer"'

# English checker text -> Urdu. Every distinct English string on the page must be listed here.
STATUS = {
    "Treaty party: local rules not independently verified": "معاہدے کا رکن: مقامی قواعد کی آزادانہ تصدیق نہیں ہوئی",
    "State-specific rules checked": "ریاستی قواعد جانچے گئے",
    "Treaty party with a reservation": "معاہدے کا رکن، تحفظات کے ساتھ",
    "Province-specific rules checked": "صوبائی قواعد جانچے گئے",
    "Foreign licence rules checked": "غیر ملکی لائسنس کے قواعد جانچے گئے",
    "Treaty party: passport restriction": "معاہدے کا رکن: پاسپورٹ کی پابندی",
    "Standard Pakistani IDP insufficient": "عام پاکستانی IDP کافی نہیں",
    "Local permit required": "مقامی پرمٹ ضروری",
    "Secondary sources only. Confirm with JPJ": "صرف ثانوی ذرائع۔ JPJ سے تصدیق کریں",
    "NZTA rule changed on 1 November 2026": "NZTA کا قاعدہ 1 نومبر 2026 کو بدلا",
    "Traffic Law Article 42 and 2025 traffic department notice": "ٹریفک قانون کا آرٹیکل 42 اور 2025 کا محکمہ ٹریفک کا نوٹس",
    "Not verified: confirm before driving": "تصدیق نہیں ہوئی: گاڑی چلانے سے پہلے پوچھ لیں",
    "Domestic rules checked: format confirm": "ملکی قواعد جانچے گئے: فارمیٹ کی تصدیق کریں",
    "Visitor rental rules checked": "وزیٹر کرایہ داری کے قواعد جانچے گئے",
    "GOV.UK checked": "GOV.UK سے جانچا گیا",
}
CHECK = {
    "Check local rules, permit format, residency and vehicle class.":
        "مقامی قواعد، پرمٹ کا فارمیٹ، رہائش کی مدت اور گاڑی کی کیٹیگری چیک کریں۔",
    "Many visitors can drive on valid overseas licence; English translation or IDP if needed. Check state and visa status.":
        "بہت سے وزیٹر درست غیر ملکی لائسنس پر گاڑی چلا سکتے ہیں؛ ضرورت ہو تو انگریزی ترجمہ یا IDP ساتھ رکھیں۔ اپنی ریاست اور ویزا کی صورتحال چیک کریں۔",
    "Brazil reserved the rule on permits from left-hand traffic countries: such drivers may need a road test. Pakistan drives on the left. Confirm with Brazilian authorities.":
        "برازیل نے بائیں ہاتھ ٹریفک والے ممالک کے پرمٹ سے متعلق ایک شرط پر تحفظ رکھا ہے، اس لیے ایسے ڈرائیوروں کا روڈ ٹیسٹ ہو سکتا ہے۔ پاکستان میں ٹریفک بائیں ہاتھ چلتی ہے۔ برازیل کے حکام سے تصدیق کریں۔",
    "Ontario example: valid home licence for visits under 3 months; longer visits require an IDP. Confirm exact format and province.":
        "انٹاریو کی مثال: 3 ماہ سے کم قیام میں اپنا درست لائسنس چل جاتا ہے؛ اس سے زیادہ قیام میں IDP چاہیے۔ فارمیٹ اور صوبے کی تصدیق کریں۔",
    "Short visits and qualifying students: valid non-EU licence, required French translation or IDP; residency rules differ.":
        "مختصر وزٹ اور اہل طلبہ: غیر یورپی یونین کا درست لائسنس، ساتھ فرانسیسی ترجمہ یا IDP ضروری؛ رہائشی افراد کے قواعد مختلف ہیں۔",
    "Visitors: valid foreign credentials; normal residents generally have six months from establishing residence.":
        "وزیٹرز: درست غیر ملکی لائسنس چلتا ہے؛ عام رہائشیوں کو عموماً رہائش شروع ہونے سے چھ ماہ ملتے ہیں۔",
    "Pakistani passports are not valid for travel to Israel. Treaty membership does not remove this restriction.":
        "پاکستانی پاسپورٹ اسرائیل کے سفر کے لیے درست نہیں۔ معاہدے کی رکنیت اس پابندی کو ختم نہیں کرتی۔",
    "Non-EU licence plus IDP or official Italian translation; generally up to one year after taking residence.":
        "غیر یورپی یونین کا لائسنس اور ساتھ IDP یا اطالوی زبان کا سرکاری ترجمہ؛ عموماً رہائش اختیار کرنے کے بعد ایک سال تک۔",
    "Japan requires a qualifying 1949 Geneva IDP for this permit route.":
        "اس راستے کے لیے جاپان 1949 جنیوا کنونشن والا اہل IDP مانگتا ہے۔",
    "Foreign visitors renting vehicles need a Chinese temporary driving permit.":
        "گاڑی کرائے پر لینے والے غیر ملکی وزیٹرز کو چین کا عارضی ڈرائیونگ پرمٹ چاہیے۔",
    "JPJ stopped converting foreign licences on 19 May 2025. Visitors staying under 12 months may drive on a valid IDP from a Geneva 1949 or Vienna 1968 country, but we found no Pakistan-specific JPJ notice. Confirm before driving.":
        "JPJ نے 19 مئی 2025 سے غیر ملکی لائسنس تبدیل کرنا بند کر دیا ہے۔ 12 ماہ سے کم قیام والے وزیٹرز جنیوا 1949 یا ویانا 1968 کے رکن ملک کے درست IDP پر گاڑی چلا سکتے ہیں، لیکن ہمیں پاکستان کے بارے میں JPJ کا کوئی مخصوص نوٹس نہیں ملا۔ گاڑی چلانے سے پہلے تصدیق کریں۔",
    "The temporary 18-month limit for car licences was set to end on 1 November 2026, so arrivals from that date get 12 months. Motorcycle and truck licences are 12 months. Confirm the current limit on the NZTA site.":
        "کار لائسنس کی عارضی 18 ماہ کی حد 1 نومبر 2026 کو ختم ہونی تھی، اس لیے اس تاریخ کے بعد آنے والوں کو 12 ماہ ملتے ہیں۔ موٹر سائیکل اور ٹرک کے لائسنس 12 ماہ ہی ہیں۔ موجودہ حد NZTA کی ویب سائٹ پر چیک کریں۔",
    "Visitors may use a foreign or international licence for one year from entry or until it expires, whichever comes first. Tourist visa holders may need an Arabic translation. Work and residence rules differ.":
        "وزیٹرز غیر ملکی یا بین الاقوامی لائسنس داخلے کی تاریخ سے ایک سال یا لائسنس کی میعاد ختم ہونے تک (جو پہلے ہو) استعمال کر سکتے ہیں۔ سیاحتی ویزا والوں کو عربی ترجمہ درکار ہو سکتا ہے۔ ورک اور رہائشی ویزا کے قواعد مختلف ہیں۔",
    "Generally no conversion for foreign residents under 12 months; valid licence and authorized IDP or accepted translation, with exceptions for employed drivers.":
        "عموماً 12 ماہ سے کم قیام والے غیر ملکی رہائشیوں کا لائسنس تبدیل نہیں ہوتا؛ درست لائسنس کے ساتھ مجاز IDP یا قابلِ قبول ترجمہ چاہیے، ملازمت پیشہ ڈرائیوروں کے لیے استثنا ہیں۔",
    "Signatory only to 1968 treaty. Confirm accepted permit format and local rules with the licensing authority before driving.":
        "صرف 1968 کے معاہدے پر دستخط کنندہ۔ گاڑی چلانے سے پہلے لائسنسنگ اتھارٹی سے قابلِ قبول پرمٹ فارمیٹ اور مقامی قواعد معلوم کریں۔",
    "DGT advises non-exempt foreign drivers to carry international permit and ID; confirm acceptance of Pakistani 1968 format.":
        "DGT کے مطابق جن غیر ملکی ڈرائیوروں کو استثنا نہیں انہیں بین الاقوامی پرمٹ اور شناختی دستاویز ساتھ رکھنی چاہیے؛ پاکستانی 1968 فارمیٹ کی قبولیت کی تصدیق کریں۔",
    "IDP and valid home licence; residents generally need UAE licence. Confirm rental and insurance requirements.":
        "IDP اور اپنا درست لائسنس چاہیے؛ رہائشیوں کو عموماً امارات کا لائسنس چاہیے۔ رینٹل اور انشورنس کی شرائط کی تصدیق کریں۔",
    "Great Britain: visitors may drive on a valid non-GB licence or IDP for up to 12 months from entry. Northern Ireland has separate rules. Use the GOV.UK checker.":
        "گریٹ برطانیہ: وزیٹرز داخلے سے 12 ماہ تک درست غیر برطانوی لائسنس یا IDP پر گاڑی چلا سکتے ہیں۔ شمالی آئرلینڈ کے قواعد الگ ہیں۔ GOV.UK کا چیکر استعمال کریں۔",
    "Check each state DMV for recognition of Pakistani licence and 1968 IDP; no uniform assurance.":
        "ہر ریاست کے DMV سے پوچھیں کہ پاکستانی لائسنس اور 1968 کا IDP تسلیم ہوتا ہے یا نہیں؛ پورے ملک میں ایک جیسی ضمانت نہیں۔",
}
SRC = {"UN treaty record": "اقوامِ متحدہ کا ریکارڈ", "Source": "ماخذ"}
# Urdu search words so people can type the country in Urdu (added to data-alias).
UR_ALIAS = {
    "Australia": "آسٹریلیا", "Bahrain": "بحرین", "Brazil": "برازیل", "Canada": "کینیڈا", "France": "فرانس",
    "Germany": "جرمنی", "Italy": "اٹلی", "Japan": "جاپان", "Mainland China": "چین", "Malaysia": "ملائیشیا",
    "New Zealand": "نیوزی لینڈ", "Saudi Arabia": "سعودی عرب ریاض جدہ", "South Korea": "جنوبی کوریا", "Spain": "اسپین سپین",
    "Türkiye": "ترکی", "United Arab Emirates": "امارات دبئی ابوظہبی شارجہ", "United Kingdom": "برطانیہ انگلینڈ لندن",
    "United States": "امریکہ", "Israel": "اسرائیل", "Qatar": "قطر", "Kuwait": "کویت", "Oman": "عمان",
}


def _en_main(root):
    s = open(os.path.join(root, EN_PATH), encoding="utf-8").read()
    return s[s.find("<main"):s.find("</main>")]


def checker(root, en):
    a = en.find("<tbody><tr data-alias=")
    b = en.find("</tbody>", a)
    rows = re.findall(r'<tr data-alias="([^"]*)"><th scope="row">([^<]*)</th><td>([^<]*)</td><td>([^<]*)</td><td><a href="([^"]*)">([^<]*)</a></td></tr>', en[a:b])
    assert len(rows) == en[a:b].count("<tr "), "checker row parse mismatch"
    out = []
    for alias, name, status, check, url, label in rows:
        st, ch, lb = html.unescape(status), html.unescape(check), html.unescape(label)
        assert st in STATUS and ch in CHECK and lb in SRC, (name, st, ch, lb)
        al = (alias.strip() + " " + UR_ALIAS.get(html.unescape(name), "")).strip()
        out.append(f'<tr data-alias="{html.escape(al)}"><th scope="row"><bdi>{name}</bdi></th><td data-label="حیثیت">{STATUS[st]}</td><td data-label="کیا چیک کریں">{CHECK[ch]}</td>'
                   f'<td data-label="ماخذ"><a href="{url}" {X}>{SRC[lb]}</a></td></tr>')
    return (
        '<section id="d90807-idp-checker" class="idp-checker" aria-label="پاکستانی IDP کی منزلوں کا چیکر" '
        'data-count="{t} میں سے {n} منزلیں دکھائی گئی ہیں۔" '
        'data-none="یہ منزل فہرست میں نہیں ہے۔ اس کا مطلب یہ نہیں کہ آپ کا پرمٹ غلط ہے۔ اس ملک کی لائسنسنگ اتھارٹی یا اپنی کار رینٹل کمپنی سے پوچھیں۔">'
        '<div class="idp-search"><label for="d90807-idp-query">ملک یا منزل</label>'
        '<input type="search" id="d90807-idp-query" dir="auto" placeholder="مثلاً Dubai، UK، Japan یا دبئی" autocomplete="off">'
        '<button type="button" id="d90807-idp-reset">صاف کریں</button></div><p id="d90807-idp-count" aria-live="polite"></p>'
        '<div class="idp-scroll" tabindex="0" role="region" aria-label="ملکوں کے نتائج، اسکرول کریں"><table><caption>ملک کی حیثیت اور سرکاری ماخذ</caption>'
        '<thead><tr><th scope="col">منزل</th><th scope="col">حیثیت</th><th scope="col">کیا چیک کریں</th><th scope="col">ماخذ</th></tr></thead><tbody>'
        + "\n".join(out) +
        '</tbody></table></div><noscript><p>تلاش کے لیے JavaScript چاہیے؛ پوری فہرست اوپر موجود ہے۔</p></noscript></section>')


def build(ns):
    root, guide_body, CODE, PHONE, R, WA = ns["ROOT"], ns["guide_body"], ns["CODE"], ns["PHONE"], ns["R"], ns["WA"]
    en = _en_main(root)
    ext = re.findall(r'href="(https?://[^"]+)"', en)

    def u(part):
        hits = [h.replace("&amp;", "&") for h in ext if part in h]
        assert hits, part
        return html.escape(hits[0].replace("&amp;", "&"))

    def L(part, text):
        return f'<a href="{u(part)}" {X}>{text}</a>'

    CALC = "/ur/calculators/tools/punjab-driving-license-fee-calculator"
    WA_IDP = "https://wa.me/923455583530?text=Assalam%20o%20Alaikum.%20I%20need%20help%20with%20my%20Punjab%20international%20driving%20permit."
    ren = "/ur/services/renewal-international-driving-license/"
    dup = "/ur/services/duplicate-international-driving-license/"

    cta_top = (f'<aside class="card quick guide-cta" aria-label="فوری مدد"><b>پنجاب کے IDP کی تجدید یا ڈپلیکیٹ کروانا ہے؟</b>'
               f'<p>رجسٹرڈ فیسیلیٹیٹر کوڈ {CODE} سے واٹس ایپ پر دستاویزات کی مفت جانچ کروائیں، یا پہلے لائسنس کی فیس کا اندازہ لگائیں۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{WA_IDP}">واٹس ایپ {PHONE}</a>'
               f'<a class="btn o" data-ga-event="guide_calculator_click" href="{CALC}">فیس کیلکولیٹر</a></div></aside>')
    cta_mid = (f'<aside class="card quick guide-cta" aria-label="دستاویزات کی جانچ"><b>درخواست مسترد ہونے کی پریشانی سے بچیں</b>'
               f'<p>مریم کی دستک کے رجسٹرڈ فیسیلیٹیٹر <b>محمد عثمان (کوڈ {CODE})</b> آپ کے شناختی کارڈ، لائسنس، پاسپورٹ اور تصویر کی جانچ کر کے درخواست درست طریقے سے جمع کروا سکتے ہیں، تاکہ کاغذات کی غلطی سے فائل نہ رکے۔</p>'
               f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{WA_IDP}">واٹس ایپ پر دستاویزات بھیجیں</a></div></aside>')
    cta_close = (f'<div class="card book guide-cta" aria-labelledby="cta-final"><h2 id="cta-final">IDP کی تجدید یا ڈپلیکیٹ میں مدد چاہیے؟</h2>'
                 f'<p>میں <b>محمد عثمان</b> ہوں، مریم کی دستک کا رجسٹرڈ فیسیلیٹیٹر (<b>کوڈ {CODE}</b>)۔ میں <b><span class="ltr">700+</span> شہریوں</b> کی مدد کر چکا ہوں اور میری <b>5 اسٹار ریٹنگ</b> ہے۔ پنجاب بھر میں IDP کی تجدید اور ڈپلیکیٹ کے لیے شفاف آن لائن مدد دستیاب ہے۔</p>'
                 f'<div class="row"><a class="btn g" data-ga-event="guide_whatsapp_click" href="{WA_IDP}">واٹس ایپ {PHONE}</a>'
                 f'<a class="btn o" data-ga-event="guide_calculator_click" href="{CALC}">اپنی فیس کا اندازہ لگائیں</a></div></div>')

    s1 = (
        '<p class="answer-block">پنجاب میں انٹرنیشنل ڈرائیونگ پرمٹ (IDP) پنجاب ٹریفک پولیس ڈرائیونگ لائسنس سسٹم کے ذریعے جاری کرتی ہے۔ تجدید اور ڈپلیکیٹ کی درخواست اب دستک ایپ سے آن لائن دی جا سکتی ہے، بیرون ملک سے بھی۔ دستک 90807 صرف IDP کی تجدید اور ڈپلیکیٹ میں مدد کرتی ہے، پہلی بار IDP بنوانے میں نہیں۔</p>'
        f'<p>2025 کی خبروں کے مطابق پنجاب کے رہائشی اور اوورسیز پاکستانی {L("propakistani.pk", "DLIMS پورٹل")} سے IDP کی تجدید آن لائن کروا سکتے ہیں۔ جون 2026 میں پنجاب حکومت نے ڈرائیونگ لائسنس کی سروسز {L("radio.gov.pk", "دستک ایپ")} میں شامل کر دیں۔ پہلے IDP کے لیے پنجاب ٹریفک پولیس سے رجوع کریں۔ خبروں کے مطابق کسی بھی شہر کا ٹریفک پولیس دفتر یا پولیس خدمت مرکز درخواست لے سکتا ہے، اور لاہور ایئرپورٹ پر مسافروں کے لیے {L("dawn.com/news/amp/1921356", "کیوسک")} بھی ہے۔ دستک 90807 صرف پنجاب میں خدمات دیتی ہے۔</p>'
        '<h3>IDP کی تجدید کے لیے دستاویزات</h3>'
        '<ul class="checklist"><li><b>شناختی کارڈ:</b> درخواست گزار کا اصل شناختی کارڈ۔</li><li><b>درست ڈرائیونگ لائسنس:</b> لائسنسنگ اتھارٹی کا جاری کردہ۔</li>'
        '<li><b>پاکستانی پاسپورٹ:</b> کم از کم چھ ماہ کی میعاد کے ساتھ، اور ویزا۔</li><li><b>لائیو تصویر:</b> سفید پس منظر پر، کندھوں تک۔</li>'
        '<li><b>میڈیکل سرٹیفکیٹ:</b> اس صورت میں جب درخواست گزار کی عمر 50 سال یا اس سے زیادہ ہو یا لائسنس کمرشل ہو۔</li><li><b>FIR کی کاپی:</b> صرف اس صورت میں جب اصل لائسنس گم ہو چکا ہو۔</li></ul>'
        '<h3>ڈپلیکیٹ IDP کے لیے دستاویزات</h3>'
        '<p>ڈپلیکیٹ IDP کے لیے شناختی کارڈ، سفید پس منظر پر لائیو تصویر، 50 سال یا اس سے زیادہ عمر یا کمرشل لائسنس پر میڈیکل سرٹیفکیٹ، اور تھانے کی اصل FIR (لائسنس گم ہونے کی رپورٹ) چاہیے۔ پروسیسنگ کا وقت محکمہ طے کرتا ہے، اور پرمٹ کوریئر سے آتا ہے۔</p>'
        f'<p>سرکاری فیس بدلتی رہتی ہے، اس لیے ہم اسے یہاں درج نہیں کرتے۔ لائسنس کی فیس کے اندازے کے لیے <a href="{CALC}">پنجاب ڈرائیونگ لائسنس فیس کیلکولیٹر</a> استعمال کریں، اور <a href="{ren}">IDP کی تجدید</a> اور <a href="{dup}">ڈپلیکیٹ IDP</a> کے سروس صفحات پڑھیں۔</p>'
        + cta_mid)

    def row(dest, found, srctext, part):
        return f"<tr><td>{dest}</td><td>{found}</td><td>{L(part, srctext)}</td></tr>"

    s2 = (
        '<p class="answer-block">کوئی ایک سرکاری فہرست ایسی نہیں جو ان تمام ممالک کے نام بتائے جو پاکستانی IDP قبول کرتے ہیں۔ پاکستان 1968 ویانا کنونشن کے 91 رکن ممالک میں شامل ہے، مگر ہر ملک خود طے کرتا ہے کہ کون، کتنی مدت اور کس گاڑی کے لیے گاڑی چلا سکتا ہے۔ سفر سے پہلے اپنی منزل کے قواعد خود چیک کریں۔</p>'
        '<p>نیچے کا ٹیبل ان منزلوں کا ہے جن کے بارے میں ہمارے قارئین سب سے زیادہ پوچھتے ہیں۔ ہر قطار میں اس ماخذ کا لنک ہے جو ہم نے استعمال کیا۔ یہ آغاز کے لیے رہنمائی ہے، آپ کے کیس پر قانونی فیصلہ نہیں۔</p>'
        '<div class="table-wrap"><table><caption>مقبول منزلوں کے لیے وزیٹر ڈرائیونگ قواعد (3 دسمبر 2026 کو جانچے گئے)</caption>'
        '<thead><tr><th scope="col">منزل</th><th scope="col">ہماری تحقیق</th><th scope="col">ماخذ</th></tr></thead><tbody>'
        + row("سعودی عرب", "غیر ملکی یا بین الاقوامی لائسنس داخلے سے ایک سال تک، یا میعاد ختم ہونے تک، جو پہلے ہو۔", "گلف نیوز، آرٹیکل 42 پر", "gulfnews.com")
        + row("متحدہ عرب امارات", "سیاحوں کو ایسا لائسنس چاہیے جو امارات قبول کرے، یا IDP۔ رینٹل کمپنیاں پاسپورٹ اور ویزا بھی مانگتی ہیں۔", "فجیرہ حکومت", "fujairah.ae")
        + row("برطانیہ", "وزیٹرز داخلے سے 12 ماہ تک درست غیر برطانوی لائسنس پر گاڑی چلا سکتے ہیں۔", "GOV.UK", "gov.uk/driving-nongb-licence")
        + row("جاپان", "صرف جنیوا 1949 کے پرمٹ قبول ہیں۔ پاکستان کا IDP 1968 فارمیٹ کا بتایا گیا ہے۔", "نیشنل پولیس ایجنسی", "npa.go.jp")
        + row("ملائیشیا", "12 ماہ سے کم قیام والے وزیٹرز معاہدے والے ملک کا درست IDP استعمال کر سکتے ہیں۔ JPJ سے تصدیق کریں۔", "JPJ سے متعلق Lowyat کی رپورٹ", "lowyat.net")
        + row("نیوزی لینڈ", "کار لائسنس کی عارضی 18 ماہ کی حد 1 نومبر 2026 کو ختم ہونی تھی۔ موجودہ حد کی تصدیق کریں۔", "NZTA", "nzta.govt.nz")
        + row("برازیل", "معاہدے سے متعلق ایک تحفظ کی وجہ سے بائیں ہاتھ ٹریفک والے ممالک کے پرمٹ پر روڈ ٹیسٹ مانگا جا سکتا ہے۔", "اقوامِ متحدہ ٹریٹی سیریز", "treaties.un.org/doc/Publication")
        + '</tbody></table></div>'
        f'<figure class="guide-figure"><img src="/assets/pakistan-idp-visitor-driving-rules-by-country-dastak-90807.webp" width="1200" height="900" loading="lazy" decoding="async" alt="{html.escape(FIG_RULES_ALT)}"></figure>')

    s3 = (
        '<p class="answer-block">یہ چیکر ویانا کنونشن 1968 کے باقی 90 رکن ممالک اور 10 دیگر منزلیں دکھاتا ہے۔ کسی ملک یا شہر کا نام لکھیں تو اس کی حیثیت اور ماخذ کا لنک سامنے آ جاتا ہے۔ صرف معاہدے کا رکن ہونا گاڑی چلانے کی اجازت نہیں، اس لیے اپنے سفر کا قاعدہ ضرور پڑھیں۔</p>'
        + checker(root, en))

    s4 = (
        '<p class="answer-block">132 ممالک کا دعویٰ میڈیا کی خبر ہے، کوئی سرکاری فہرست نہیں۔ ڈان نے یکم جولائی 2025 کو رپورٹ کیا کہ لاہور کے ایک ٹریفک افسر کے مطابق پاکستانی پرمٹ 132 ممالک میں تسلیم کیا جاتا ہے۔ ہمیں ایسی کوئی شائع شدہ سرکاری فہرست نہیں ملی جس میں ان ممالک کے نام ہوں۔</p>'
        f'<p>پرو پاکستانی نے بھی نومبر 2024 میں یہی تعداد شائع کی۔ یہ تعداد ان باتوں سے بھی ٹکراتی ہے جو ہم خود جانچ سکتے ہیں۔ 1968 کے معاہدے کے 91 رکن ہیں؛ اس سے باہر کے ممالک کے اپنے انتظامات ہو سکتے ہیں، لیکن جاپان صرف 1949 جنیوا فارمیٹ مانتا ہے۔ اس لیے 132 کو وعدہ نہیں بلکہ ایسا حوالہ سمجھیں جس پر احتیاط ضروری ہے۔ اصل رپورٹ {L("dawn.com/news/amp/1921356", "ڈان")} پر پڑھیں۔</p>')

    s5 = (
        '<p class="answer-block">پاکستان 19 مارچ 1986 کو سڑک ٹریفک کے 1968 ویانا کنونشن میں شامل ہوا۔ اقوامِ متحدہ کے ریکارڈ میں 91 رکن اور 36 دستخط کنندہ ممالک ہیں، یعنی پاکستان کے علاوہ 90 ممالک اس کے پابند ہیں۔ رکن ہونے کا مطلب مشترکہ معاہدہ ہے، آزادانہ گاڑی چلانے کا حق نہیں۔</p>'
        f'<p>مکمل فہرست اوپر چیکر میں ہے، جسے {L("ViewDetailsIII", "اقوامِ متحدہ ٹریٹی کلیکشن")} سے ملایا گیا ہے۔ کچھ ممالک نے تحفظات درج کروائے ہیں۔ مثال کے طور پر برازیل نے ان ممالک کے پرمٹ سے متعلق ایک شرط پر تحفظ رکھا جہاں ٹریفک بائیں ہاتھ چلتی ہے، اور پاکستان انہی میں سے ہے۔ آج برازیل کے حکام اسے کیسے لاگو کرتے ہیں، یہ ان سے پوچھیں۔ معاہدے کی فہرست سفری مشورہ بھی نہیں، اس لیے پاسپورٹ، ویزا اور داخلے کے قواعد ہر ملک کے الگ سے چیک کریں۔</p>')

    s6 = (
        '<p class="answer-block">سعودی عرب میں ٹریفک قانون کا آرٹیکل 42 وزیٹرز کو داخلے کی تاریخ سے ایک سال تک، یا لائسنس کی میعاد ختم ہونے تک، غیر ملکی یا بین الاقوامی لائسنس استعمال کرنے دیتا ہے۔ امارات میں سیاحوں کو ایسا لائسنس چاہیے جو امارات قبول کرے، یا IDP، اور رینٹل کمپنیاں اپنی جانچ الگ لگاتی ہیں۔</p>'
        '<p><b>سعودی عرب۔</b> جنرل ڈائریکٹوریٹ آف ٹریفک نے 2025 میں ایک سال کے قاعدے کی تصدیق کی۔ خلیجی ممالک کے جاری کردہ IDP خلیجی ممالک کے درمیان گاڑی چلانے کے لیے درست نہیں۔ گلف نیوز نے یہ بھی بتایا کہ سیاحتی ویزا والوں کو پرمٹ کا عربی ترجمہ درکار ہو سکتا ہے، اس لیے گاڑی لینے سے پہلے رینٹل کمپنی سے پوچھ لیں۔</p>'
        '<p><b>متحدہ عرب امارات۔</b> خلیجی ممالک اور کچھ دوسرے ممالک کے شہری اپنے ملک کے لائسنس پر گاڑی چلا سکتے ہیں۔ باقی لوگوں کو IDP ساتھ رکھنا ہوتا ہے۔ سیاحتی یا وزٹ ویزا پر آنے والے کو IDP کے بغیر گاڑی نہیں چلانی چاہیے، ورنہ حادثے کی صورت میں سنگین نتائج ہو سکتے ہیں۔ رہائشیوں کو عموماً امارات کا اپنا لائسنس چاہیے۔</p>')

    s7 = (
        '<p class="answer-block">گریٹ برطانیہ وزیٹرز کو داخلے سے 12 ماہ تک درست غیر برطانوی لائسنس پر گاڑی چلانے دیتا ہے۔ یورپی ممالک اپنی اپنی وزیٹر اور رہائش کی حدیں طے کرتے ہیں، اور بہت سے IDP یا ترجمہ مانگتے ہیں۔ برازیل روڈ ٹیسٹ مانگ سکتا ہے۔</p>'
        f'<p>برطانیہ کے لیے {L("gov.uk/driving-nongb-licence", "GOV.UK چیکر")} دیکھیں۔ 12 ماہ بعد رہائشی کو عام طور پر برطانوی عارضی (پروویژنل) لائسنس کے لیے درخواست دینی اور تھیوری اور پریکٹیکل ٹیسٹ پاس کرنے ہوتے ہیں۔ شمالی آئرلینڈ کے قواعد الگ ہیں۔</p>'
        '<p>جرمنی، فرانس، اٹلی اور اسپین کے لیے اس ملک کے سرکاری ٹرانسپورٹ یا پولیس کے صفحے پر قواعد پڑھیں۔ رہائشیوں کو عموماً لائسنس تبدیل کروانے سے پہلے مختصر مدت ملتی ہے، اکثر چھ ماہ سے ایک سال۔ سیاحوں، طلبہ اور ملازمین کے قواعد مختلف ہیں، اس لیے وہ قاعدہ دیکھیں جو آپ کے سفر پر لاگو ہو۔</p>')

    s8 = (
        '<p class="answer-block">جاپان صرف 1949 جنیوا فارمیٹ کا پرمٹ قبول کرتا ہے، جبکہ پاکستانی IDP کو 1968 فارمیٹ بتایا گیا ہے۔ ملائیشیا مختصر قیام کے وزیٹرز کو معاہدے والے ملک کا IDP استعمال کرنے دیتا ہے۔ نیوزی لینڈ نے یکم نومبر 2026 سے آنے والوں کے لیے کار لائسنس کی حد دوبارہ 12 ماہ کر دی۔</p>'
        '<p><b>جاپان۔</b> جاپان کی نیشنل پولیس ایجنسی جنیوا 1949 کا IDP داخلے سے ایک سال تک قبول کرتی ہے۔ سرکاری ذرائع کے مطابق پاکستان اپنا IDP 1968 ویانا کنونشن کے تحت جاری کرتا ہے، اس لیے پبلک ٹرانسپورٹ یا جاپان کے اپنے لائسنس کے راستے کا منصوبہ بنائیں۔</p>'
        f'<p><b>ملائیشیا۔</b> 19 مئی 2025 کو روڈ ٹرانسپورٹ ڈپارٹمنٹ نے غیر ملکی لائسنس تبدیل کرنا بند کر دیا۔ {L("lowyat.net", "Lowyat")} اور {L("bernama.com", "Bernama")} کے مطابق 12 ماہ سے کم قیام والے وزیٹرز 1949 یا 1968 کے کنونشن کے رکن ملک کا درست IDP استعمال کر سکتے ہیں۔ یہ بات ہمیں صرف خبروں میں ملی، اس لیے کرائے پر گاڑی لینے سے پہلے {L("jpj.gov.my", "JPJ")} سے تصدیق کریں۔</p>'
        f'<p><b>نیوزی لینڈ۔</b> حکومت نے 2024 میں عارضی اقدام کے طور پر کار لائسنس کی حد 12 سے بڑھا کر 18 ماہ کی، اور {L("legislation.govt.nz", "قاعدے")} کے مطابق یہ 1 نومبر 2026 کو ختم ہوتی ہے۔ موٹر سائیکل اور ٹرک کے لائسنس 12 ماہ ہی رہتے ہیں۔ موجودہ حد کے لیے {L("nzta.govt.nz", "NZTA")} دیکھیں۔</p>')

    s9 = (
        '<p class="answer-block">1968 فارمیٹ کا پرمٹ کنونشن کے تحت زیادہ سے زیادہ تین سال تک درست ہو سکتا ہے، لیکن آپ کے قومی لائسنس کی میعاد سے زیادہ نہیں۔ خبروں میں پنجاب کے لیے ایک سال اور تین سال کے آپشن بتائے گئے ہیں۔ اختتامی تاریخ پرمٹ پر لکھی ہوتی ہے، اس لیے ہر سفر سے پہلے دیکھ لیں۔</p>'
        '<p>آپ کا IDP صرف آپ کے اصل پاکستانی لائسنس کے ساتھ کام کرتا ہے، اس لیے دونوں ساتھ رکھیں۔ لائسنس کی مدت ختم ہو چکی ہو تو پہلے اس کی تجدید کروائیں۔ ہماری <a href="/ur/guides/punjab-driving-license-renewal-from-abroad/">بیرون ملک سے پنجاب ڈرائیونگ لائسنس کی تجدید</a> گائیڈ بتاتی ہے کہ اوورسیز پاکستانی یہ کیسے کر سکتے ہیں، اور <a href="/ur/guides/how-to-track-driving-license-in-punjab/">لائسنس ٹریکنگ گائیڈ</a> سے اسٹیٹس چیک کریں۔</p>')

    s10 = (
        '<p class="answer-block">بیرون ملک گاڑی کرائے پر لینے سے پہلے پاسپورٹ، اپنا درست پاکستانی لائسنس، IDP اور ویزا یا انٹری اسٹیمپ ساتھ رکھیں۔ رینٹل کمپنی سے تحریری طور پر پوچھیں کہ وہ کون سی دستاویزات اور گاڑی کی کیٹیگریز قبول کرتی ہے، کیونکہ کمپنی کے اصول قانون سے سخت ہو سکتے ہیں۔</p>'
        '<ol><li>تصدیق کریں کہ آپ کا لائسنس اور IDP دونوں پورے سفر کے دوران درست ہیں۔</li><li>منزل کا سرکاری وزیٹر قاعدہ پڑھیں اور وقت کی حد نوٹ کر لیں۔</li>'
        '<li>رینٹل کمپنی اور انشورنس والوں سے پوچھیں کہ وہ پاکستانی IDP کے بارے میں کیا قبول کرتے ہیں۔</li><li>کم از کم ڈرائیونگ عمر اور اپنے لائسنس پر گاڑی کی کیٹیگری چیک کریں۔</li>'
        '<li>کاغذی کاپیاں ساتھ رکھیں، کیونکہ کچھ کاؤنٹر ڈیجیٹل کاپی قبول نہیں کرتے۔</li></ol>'
        f'<figure class="guide-figure"><img src="/assets/pakistan-idp-car-rental-checklist-abroad-dastak-90807.webp" width="1200" height="896" loading="lazy" decoding="async" alt="{html.escape(FIG_CHECK_ALT)}"></figure>'
        '<p class="ur-note">یہ گائیڈ عمومی معلومات ہے، قانونی مشورہ نہیں۔ قواعد بدلتے رہتے ہیں، اس لیے سفر سے پہلے متعلقہ سرکاری ادارے سے تصدیق کر لیں۔</p>')

    sections = [
        ("پنجاب IDP: کون جاری کرتا ہے، تجدید اور ڈپلیکیٹ کا طریقہ", s1),
        ("کن ممالک میں پاکستانی انٹرنیشنل ڈرائیونگ لائسنس قابلِ قبول ہے؟", s2),
        ("اپنی منزل کے لیے ملکوں کا چیکر استعمال کریں", s3),
        ("کیا پاکستانی IDP 132 ممالک میں درست ہے؟ ہماری تحقیق", s4),
        ("ویانا کنونشن 1968 کے باقی 90 ممالک", s5),
        ("خلیجی ممالک: امارات اور سعودی عرب میں وزیٹرز کے قواعد", s6),
        ("برطانیہ، یورپ اور برازیل: پاکستانی ڈرائیور کیا چیک کریں؟", s7),
        ("جاپان، ملائیشیا اور نیوزی لینڈ: خاص قواعد", s8),
        ("پاکستانی انٹرنیشنل ڈرائیونگ لائسنس کتنی مدت کے لیے درست ہے؟", s9),
        ("بیرون ملک گاڑی کرائے پر لینے سے پہلے عملی چیک لسٹ", s10),
    ]
    body = guide_body(
        "پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ (IDP) آپ کے لائسنس کا ترجمہ ہے جو بیرون ملک حکام کو دکھایا جاتا ہے۔ یہ ہر ملک میں گاڑی چلانے کی اجازت نہیں: ہر ملک وزیٹرز کے لیے اپنے قواعد خود طے کرتا ہے۔ پنجاب کے رہائشی IDP کی تجدید یا ڈپلیکیٹ آن لائن کروا سکتے ہیں، اور یہ گائیڈ آپ کی منزل کے قواعد چیک کرنے میں مدد دیتی ہے۔",
        sections, hero=(IMG + ".webp", HERO_ALT),
        related=(("/ur/services/renewal-international-driving-license/", "انٹرنیشنل ڈرائیونگ لائسنس کی تجدید", "پنجاب میں IDP کی تجدید، دستاویزات اور آن لائن بکنگ"),
                 ("/ur/services/duplicate-international-driving-license/", "ڈپلیکیٹ انٹرنیشنل ڈرائیونگ لائسنس", "IDP گم ہونے پر ڈپلیکیٹ کا طریقہ"),
                 R["abroad_guide"], R["track"], R["calc"]),
        sources=((u("treaties.un.org/Pages"), "اقوامِ متحدہ ٹریٹی کلیکشن: سڑک ٹریفک کنونشن 1968 (سرکاری)"), (u("gov.uk/driving-nongb-licence"), "GOV.UK: برطانیہ میں غیر برطانوی لائسنس (سرکاری)"),
                 (u("npa.go.jp"), "جاپان نیشنل پولیس ایجنسی (سرکاری)"), (u("nzta.govt.nz"), "NZTA نیوزی لینڈ (سرکاری)"), (u("jpj.gov.my"), "JPJ ملائیشیا (سرکاری)"),
                 (u("dawn.com/news/amp/1921356"), "ڈان: 132 ممالک کا دعویٰ (خبر)"), ("https://dastak.punjab.gov.pk/", "سرکاری دستک پورٹل")),
        doorstep=False)
    k = '</div>\n<nav class="guide-contents'
    assert body.count(k) == 1
    body = body.replace(k, "</div>" + cta_top + '\n<nav class="guide-contents', 1)
    i, j = body.index('<div class="card book">'), body.index("<!--GFAQ-->")
    body = body[:i] + cta_close + body[j:]
    faqs = [
        ("کیا پاکستانی IDP امارات میں درست ہے؟ (UAE mein Pakistani IDP valid hai?)",
         "امارات میں سیاحوں کو ایسا لائسنس چاہیے جو امارات قبول کرے، یا IDP۔ اپنا پاکستانی لائسنس اور IDP دونوں ساتھ رکھیں، اور رینٹل کمپنی سے شرط کی تصدیق کر لیں۔"),
        ("کیا میں پاکستانی IDP سے سعودی عرب میں گاڑی چلا سکتا ہوں؟",
         "وزیٹرز غیر ملکی یا بین الاقوامی لائسنس داخلے کی تاریخ سے ایک سال تک، یا میعاد ختم ہونے تک، استعمال کر سکتے ہیں۔ ورک یا فیملی ویزا پر رہنے والوں کے قواعد مختلف ہیں۔"),
        ("کیا پاکستانی ڈرائیونگ لائسنس برطانیہ میں درست ہے؟",
         "وزیٹرز داخلے سے 12 ماہ تک درست غیر برطانوی لائسنس یا IDP پر گاڑی چلا سکتے ہیں۔ اس کے بعد رہائشیوں کو برطانوی لائسنس کے لیے درخواست دینی ہوتی ہے۔ اپنے کیس کے لیے GOV.UK کا چیکر دیکھیں۔"),
        ("کیا میں پاکستانی لائسنس سے ملائیشیا میں گاڑی چلا سکتا ہوں؟",
         "خبروں کے مطابق 12 ماہ سے کم قیام والے وزیٹرز معاہدے والے ملک کا درست IDP استعمال کر سکتے ہیں۔ ہمیں پاکستان کے بارے میں JPJ کا کوئی مخصوص نوٹس نہیں ملا، اس لیے پہلے JPJ سے تصدیق کریں۔"),
        ("کیا جاپان پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ قبول کرتا ہے؟",
         "جاپان صرف 1949 جنیوا فارمیٹ قبول کرتا ہے، اور پاکستانی IDP کو 1968 فارمیٹ بتایا گیا ہے۔ سفر سے پہلے جاپان آٹو موبائل فیڈریشن سے پوچھ لیں۔"),
        ("کتنے ممالک پاکستانی IDP قبول کرتے ہیں؟ (International license kin mulkon mein valid hai?)",
         "کوئی سرکاری تعداد موجود نہیں۔ 132 کی تعداد میڈیا رپورٹس سے آئی ہے اور اس کے پیچھے کوئی شائع شدہ فہرست نہیں۔"),
        ("کیا IDP کے ساتھ اپنا پاکستانی لائسنس بھی ساتھ رکھنا ضروری ہے؟",
         "جی ہاں۔ IDP صرف ترجمہ ہے اور آپ کے درست قومی لائسنس کے ساتھ ہی کام کرتا ہے۔"),
        ("کیا میں بیرون ملک سے پنجاب کا IDP renew کروا سکتا ہوں؟",
         "جی ہاں۔ خبروں کے مطابق اوورسیز پاکستانی IDP آن لائن renew کروا سکتے ہیں، اور دستک 90807 تجدید اور ڈپلیکیٹ میں مدد کرتی ہے۔ اپنے لائسنس کی تفصیل واٹس ایپ پر بھیج دیں۔"),
        ("کیا دستک 90807 سے پہلی بار IDP بنوایا جا سکتا ہے؟",
         "نہیں۔ ہم صرف IDP کی تجدید اور ڈپلیکیٹ میں مدد کرتے ہیں، اور صرف پنجاب میں خدمات دیتے ہیں۔ پہلے IDP کے لیے پنجاب ٹریفک پولیس سے رجوع کریں۔"),
        ("کیا اوورسیز پاکستانی ختم شدہ لائسنس بیرون ملک سے renew کروا سکتے ہیں؟",
         "کئی صورتوں میں ہاں، لیکن جو لائسنس پانچ سال یا اس سے زیادہ پہلے ختم ہو چکا ہو وہ آن لائن تجدید نہیں ہو سکتا؛ پنجاب میں پولیس خدمت مرکز، ای خدمت مرکز یا کسی بھی ٹریفک لائسنسنگ آفس میں خود جانا ہوگا۔ دوسری صورتوں کے لیے واٹس ایپ پر پوچھیں۔"),
        ("معاہدے کی حیثیت کہاں چیک کروں؟",
         "اقوامِ متحدہ ٹریٹی کلیکشن میں 1968 ویانا کنونشن کے موجودہ رکن ممالک اور ان کے تحفظات دیکھے جا سکتے ہیں۔"),
    ]
    return dict(
        path="/guides/" + SLUG + "/", kind="guide", main_class="service-detail page-shell", en_title="Pakistan International Driving License Valid Countries",
        faq_h2="پاکستانی IDP سے متعلق اکثر پوچھے جانے والے سوالات", date="2026-12-05",
        css=["/assets/guide-extras.css?v=4", "/assets/idp-checker.css?v=3"], js=["/assets/idp-checker.js?v=2"],
        meta="شائع: 5 دسمبر 2026 · قواعد کی جانچ: 3 دسمبر 2026 · تحریر: محمد عثمان، رجسٹرڈ فیسیلیٹیٹر",
        title="پاکستانی انٹرنیشنل ڈرائیونگ لائسنس: کن ممالک میں درست؟ 2026",
        desc="پاکستانی انٹرنیشنل ڈرائیونگ پرمٹ کن ممالک میں چلتا ہے؟ پنجاب IDP کی تجدید، سعودی عرب، امارات، برطانیہ، جاپان اور ملائیشیا کے قواعد، ماخذ اور ملکوں کا چیکر۔",
        h1="پاکستان انٹرنیشنل ڈرائیونگ لائسنس: کن ممالک میں درست ہے؟", eyebrow='<p class="eyebrow">ڈرائیونگ لائسنس گائیڈ · پنجاب، پاکستان</p>',
        og=OG, og_alt=HERO_ALT, crumbs=[("گائیڈز", "/ur/guides/"), ("IDP درست ممالک", "/ur/guides/" + SLUG + "/")],
        body=body, faqs=faqs)
