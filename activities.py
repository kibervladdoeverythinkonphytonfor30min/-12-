import hashlib
import io
import time
from contextlib import closing, suppress

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image
from sklearn.linear_model import LinearRegression

from data import ROOT, connect, document, save


def student():
    """Прийняти анкету, показати медіа та записи SQLite."""
    entry, records = st.tabs(["Анкета", "Записи SQLite"])
    with entry:
        name = st.text_input("Ім’я").strip()
        age = st.number_input("Вік", 14, 100, 18)
        major = st.selectbox("Спеціальність", ["Інформатика", "Право", "Економіка"])
        gpa = st.slider("Середній бал", 0.0, 5.0, 4.0, 0.1)
        dorm = st.checkbox("Проживаю у гуртожитку")
        photo = st.file_uploader("Фото", type=["jpg", "jpeg", "png"])
        if st.button("Надіслати"):
            try:
                if not name:
                    raise ValueError("Введіть ім’я.")
                raw = photo.getvalue() if photo else None
                if photo:
                    with Image.open(io.BytesIO(raw)) as picture:
                        picture.verify()
                save("students", (name, age, major, gpa, dorm))
                st.session_state.card = (name, age, major, gpa, dorm, raw)
            except (ValueError, OSError, SyntaxError) as error:
                st.error(f"Не вдалося прийняти анкету: {error}")
        if "card" in st.session_state:
            n, a, m, g, d, raw = st.session_state.card
            with st.container(border=True):
                st.subheader(n)
                st.text(f"Вік: {a}   •   {m}\nСередній бал: {g:.1f}\nГуртожиток: {'так' if d else 'ні'}")
                if raw:
                    st.image(raw, width=180)
        media = st.file_uploader("Аудіо або відео", type=["mp3", "wav", "mp4"])
        if media and media.size:
            if media.name.lower().endswith(".mp4"):
                st.video(media)
            else:
                st.audio(media, format="audio/wav" if media.name.lower().endswith(".wav") else "audio/mpeg")
        if st.button("Імітувати обробку"):
            bar = st.progress(0)
            for percent in range(10, 101, 10):
                time.sleep(0.05)
                bar.progress(percent)
    with records, closing(connect()) as db:
        st.dataframe(pd.read_sql_query("SELECT * FROM students ORDER BY id DESC", db))


def events():
    """Зберігати побудований графік, лічильник і редагований набір у сеансі."""
    func = st.selectbox("Функція", ["sin", "cos", "exp"])
    amplitude = st.slider("Амплітуда", 0.0, 5.0, 1.0)
    frequency = st.slider("Частота / коефіцієнт експоненти", 0.0, 3.0, 1.0)
    if st.button("Побудувати графік"):
        x = np.linspace(0, 2, 201)
        arg = frequency * x
        y = np.exp(arg) if func == "exp" else getattr(np, func)(2 * np.pi * arg)
        st.session_state.graph = pd.DataFrame({"x": x, func: amplitude * y}).set_index("x")
    if "graph" in st.session_state:
        st.line_chart(st.session_state.graph)
    if st.button("Додати натискання"):
        st.session_state.count = st.session_state.get("count", 0) + 1
    st.metric("Натискання", st.session_state.get("count", 0))
    value = st.text_input("Навчальне значення", value=st.query_params.get("value", ""))
    if st.button("Запам’ятати"):
        st.session_state.last = value
        # URL відновлює значення навіть після F5; поле для відкритих даних.
        st.query_params["value"] = value
    st.write("Останнє значення:", st.session_state.get("last", st.query_params.get("value", "")))
    upload = st.file_uploader("Таблиця CSV (UTF-8, роздільник — кома)", type="csv")
    if upload:
        raw = upload.getvalue()
        digest = hashlib.sha256(raw).hexdigest()
        try:
            if st.session_state.get("digest") != digest:
                st.session_state.original = pd.read_csv(io.BytesIO(raw))
                st.session_state.digest = digest
            edited = st.data_editor(st.session_state.original, key="editor_" + digest)
            st.session_state.edited = edited.copy()
            st.caption("Поточна копія у пам’яті")
            st.dataframe(st.session_state.edited)
        except (ValueError, UnicodeError) as error:
            st.error(f"Перевірте формат CSV: {error}")


@st.cache_data
def sales(raw):
    """Прочитати продажі; кожний рядок відповідає одному чеку."""
    df = pd.read_csv(io.BytesIO(raw), parse_dates=["date"])
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="raise")
    if df.empty or df[["date", "category", "revenue"]].isna().any().any():
        raise ValueError("Немає повних даних.")
    return df


def dashboard():
    """Відфільтрувати чеки й агрегувати їх за датою та категорією."""
    try:
        df = sales((ROOT / "sales.csv").read_bytes())
    except (OSError, ValueError, KeyError) as error:
        st.error(f"Помилка sales.csv: {error}")
        return
    dates = df.date.dt.date
    period = st.sidebar.date_input("Період", (dates.min(), dates.max()))
    categories = st.sidebar.multiselect("Категорії", df.category.unique(), default=list(df.category.unique()))
    if len(period) != 2:
        st.info("Виберіть кінцеву дату.")
        return
    rows = df[dates.between(*period) & df.category.isin(categories)]
    a, b = st.columns(2)
    a.metric("Загальний дохід", f"{rows.revenue.sum():.2f} грн")
    b.metric("Середній чек", f"{rows.revenue.mean():.2f} грн" if len(rows) else "—")
    if rows.empty:
        st.info("За цими умовами продажів немає.")
        return
    with st.container():
        base = alt.Chart(rows)
        st.altair_chart(base.mark_line(point=True).encode(x=alt.X("date:T", title="День"), y=alt.Y("sum(revenue):Q", title="Дохід, грн")))
        st.altair_chart(base.mark_bar().encode(x=alt.X("category:N", title="Категорія"), y=alt.Y("sum(revenue):Q", title="Дохід, грн")))


def survey():
    """Зберегти відповіді у CSV, вкладення у SQLite та порахувати відгуки."""
    with st.form("survey"):
        name = st.text_input("Ім’я")
        comment = st.text_area("Ваш відгук")
        rating = st.slider("Оцінка курсу", 1, 5, 4)
        topics = st.multiselect("Що сподобалося?", ["Практика", "Лекції", "Матеріали"])
        file = st.file_uploader("Додатковий відгук", type=["txt", "pdf"])
        if st.form_submit_button("Зберегти відгук"):
            if not comment.strip() or (file and not file.size):
                st.error("Додайте текст відгуку та перевірте вкладення.")
            else:
                save("feedback", (name.strip(), comment.strip(), rating, ", ".join(topics),
                                  file.name if file else "", file.getvalue() if file else None))
                st.success("Відгук збережено.")
    with closing(connect()) as db:
        st.metric("Кількість відгуків", db.execute("SELECT COUNT(*) FROM feedback").fetchone()[0])


@st.cache_resource
def train():
    """Навчити лінійну регресію на п’яти навчальних продажах паперу."""
    return LinearRegression().fit([[1], [2], [3], [4], [5]], [150, 270, 390, 510, 630])


def prediction():
    """Оцінити вартість замовлення за кількістю пачок паперу."""
    st.write("Навчальна модель вартості замовлення паперу з доставкою.")
    count = st.slider("Кількість пачок", 1, 10, 3)
    amount = train().predict([[count]])[0]
    st.success(f"Прогнозована вартість: {amount:.2f} грн")


def office():
    """Створити документ із перевірених полів і запропонувати завантаження."""
    name = st.text_input("Ім’я")
    position = st.text_input("Посада")
    date = st.date_input("Дата заяви")
    reason = st.text_area("Причина звернення")
    if st.button("Згенерувати"):
        if all(field.strip() for field in (name, position, reason)):
            st.download_button("Завантажити заяву", document(name, position, date, reason),
                               "Заява.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        else:
            st.error("Заповніть ім’я, посаду й причину звернення.")
