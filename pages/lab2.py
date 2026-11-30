"""Лабораторне заняття № 2. Інтерактивні віджети Streamlit."""
from operator import add, sub, mul, truediv

import streamlit as st


def calculate(left, right, operation):
    """Виконати вибрану операцію та перевірити дільник."""
    operations = {"+": add, "−": sub, "×": mul, "÷": truediv}
    if operation == "÷" and right == 0:
        raise ValueError("Ділити на нуль не можна.")
    return operations[operation](left, right)


st.set_page_config(page_title="Лабораторна № 2", layout="wide")
st.title("Лабораторна робота № 2")
st.markdown("**Тема 12.** Створення веб-інтерфейсів з використанням віджетів.")
st.header("1. Середовище")
st.text("Застосунок працює на Python зі Streamlit.")
st.code("python -m pip install streamlit\npython -m streamlit run lab2.py", language="bash")

st.header("2. Персоналізоване привітання")
name = st.text_input("Ваше ім’я").strip()
if name:
    st.text(f"Вітаю, {name}!")
else:
    st.warning("Введіть ім’я, щоб отримати привітання.")

st.header("3. Калькулятор")
a, b = st.columns(2)
left = a.number_input("Перше число", -1e12, 1e12, 12.0)
right = b.number_input("Друге число", -1e12, 1e12, 3.0)
operation = st.radio("Операція", ["+", "−", "×", "÷"], horizontal=True)
try:
    answer = calculate(left, right, operation)
    st.success(f"Результат: {answer:.12g}")
except ValueError as error:
    st.error(str(error))

st.header("4. Діапазон чисел")
low, high = st.slider("Межі включно", -50, 50, (1, 5))
numbers = list(range(low, high + 1))
st.write("Кількість чисел:", len(numbers))
if st.checkbox("Обчислити суму та середнє"):
    total = sum(numbers)
    st.write(f"Сума: {total} · Середнє: {total / len(numbers):g}")

st.header("5. Графік квадратів")
kind = st.selectbox("Тип графіка", ["Лінійний", "Стовпчиковий", "Точковий"])
chart = {"Лінійний": st.line_chart, "Стовпчиковий": st.bar_chart,
         "Точковий": st.scatter_chart}[kind]
# Обидва масиви будуються з одного діапазону, тому точки відповідають їхнім x.
chart({"x": numbers, "x²": [x * x for x in numbers]}, x="x", y="x²")

st.header("6. Лічильник")
# Стан належить поточному сеансу. Інші віджети не скидають лічильник.
if "lab2_count" not in st.session_state:
    st.session_state.lab2_count = 0
if st.button("Додати натискання"):
    st.session_state.lab2_count += 1
st.metric("Кількість натискань", st.session_state.lab2_count)

st.header("7. Аналіз")
st.markdown("""**Реактивність.** Після зміни віджета Streamlit повторно виконує
сценарій згори вниз з актуальними значеннями. Тому калькулятор одразу
оновлює відповідь. Локальні змінні створюються заново, а лічильник
зберігається в session_state протягом сеансу.

**Порівняння з Flask.** У Flask розробник задає маршрути й обробники
HTTP-запитів і формує відповіді, часто через HTML-шаблони. У Streamlit
виклики Python описують віджети та їхні результати на одній сторінці.

**Для аналітики.** Віджети й графіки пришвидшують створення прототипів.
Повторні обчислення на великих даних можуть сповільнювати інтерфейс;
чисті перетворення варто кешувати. Можливості тонкого налаштування
інтерфейсу обмежені, а довготривалі дані потребують окремого сховища.""")
