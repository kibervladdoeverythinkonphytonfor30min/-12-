import streamlit as st
from activities import student, events, dashboard, survey, prediction, office

st.set_page_config(page_title="Лабораторна робота", layout="wide")
pages = ["Основи", "Анкета та медіа", "Події", "Продажі", "Опитування", "Прогноз", "Заява"]
page = st.sidebar.radio("Розділ", pages)
if page == pages[0]:
    st.title("Лабораторна робота з Streamlit")
    st.subheader("Формула Ейлера")
    st.write("Ця тотожність пов’язує експоненту, уявну одиницю та число π.")
    st.latex(r"e^{i\pi}+1=0")
else:
    st.title(page)
    dict(zip(pages[1:], [student, events, dashboard, survey, prediction, office]))[page]()
