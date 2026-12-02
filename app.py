

import streamlit as st
from docx import Document
from pypdf import PdfReader
from io import BytesIO
from datetime import datetime

st.set_page_config(
    page_title="ProjectCheck AI",
    page_icon="📚",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background: #f3f6fc;
}
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #142b50;
}
.subtitle {
    color: #64748b;
    font-size: 16px;
}
.panel {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e1e8f2;
    margin-bottom: 15px;
}
div.stButton > button {
    background: #2457d6;
    color: white;
    border-radius: 10px;
    border: none;
    min-height: 45px;
    font-weight: 600;
}
div.stButton > button:hover {
    background: #173eaa;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# HEADER
st.markdown(
    '<div class="main-title">📚 ProjectCheck AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Интеллектуальная система анализа учебных проектов</div>',
    unsafe_allow_html=True
)

st.write("")
st.divider()

# SIDEBAR
with st.sidebar:
    st.title("⚙️ Панель системы")
    st.write("ProjectCheck AI")
    st.write("Версия: 1.0")
    st.divider()
    st.write("📄 PDF и Word")
    st.write("🔍 Анализ структуры")
    st.write("📊 Оценивание")
    st.write("📝 Отчёты")
    st.divider()
    st.caption("Демонстрационный прототип")

# DOCUMENT READER
def read_document(file):
    text = ""

    if file.name.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(file.getvalue()))

        for page in reader.pages:
            text += (page.extract_text() or "") + "\n"

    elif file.name.lower().endswith(".docx"):
        doc = Document(BytesIO(file.getvalue()))

        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

        for table in doc.tables:
            for row in table.rows:
                text += " ".join(
                    cell.text for cell in row.cells
                ) + "\n"

    return text


# ANALYSIS
def check_project(text):
    checks = [
        ("Введение", ["введение"]),
        ("Заключение", ["заключение"]),
        ("Список литературы", [
            "список литературы",
            "библиографический список"
        ]),
        ("Основная часть", ["глава", "содержание"]),
        ("Цель исследования", [
            "цель исследования",
            "цель работы"
        ]),
        ("Задачи исследования", ["задачи исследования"]),
        ("Актуальность темы", ["актуальность"]),
        ("Научные источники", [
            "источник",
            "литература"
        ]),
        ("Методология", [
            "методология",
            "методы исследования"
        ]),
        ("Выводы", ["выводы"])
    ]

    lower_text = text.lower()
    results = []
    score = 0

    for name, keywords in checks:
        found = any(word in lower_text for word in keywords)

        if found:
            score += 10

        results.append({
            "name": name,
            "found": found
        })

    recommendations = []

    for result in results:
        if not result["found"]:
            recommendations.append(
                "Проверьте наличие раздела: " + result["name"]
            )

    word_count = len(text.split())

    if word_count < 500:
        recommendations.append(
            "Документ содержит менее 500 слов. "
            "Проверьте полноту извлечённого текста."
        )

    return score, results, recommendations


# MAIN PAGE
st.markdown("### 🗂️ Проверка учебного проекта")

st.markdown("""
<div class="panel">
<b>Добро пожаловать в ProjectCheck AI!</b><br>
Загрузите учебный документ, чтобы получить
автоматический анализ его структуры и рекомендации.
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "📎 Выберите документ для проверки",
    type=["pdf", "docx"],
    help="Поддерживаются PDF и Word DOCX"
)

if uploaded_file:

    try:
        text = read_document(uploaded_file)

        if not text.strip():
            st.error(
                "Не удалось извлечь текст. "
                "Возможно, PDF содержит только сканированные страницы."
            )

        else:
            st.success("✅ Документ успешно загружен!")

            word_count = len(text.split())

            col1, col2, col3 = st.columns(3)

            col1.metric("📄 Файл", uploaded_file.name)
            col2.metric("📝 Количество слов", word_count)
            col3.metric("🔠 Символы", len(text))

            st.divider()

            if st.button(
                "🔍 НАЧАТЬ АНАЛИЗ",
                use_container_width=True
            ):

                score, results, recommendations = check_project(text)

                st.session_state["score"] = score
                st.session_state["results"] = results
                st.session_state["recommendations"] = recommendations
                st.session_state["filename"] = uploaded_file.name
                st.session_state["word_count"] = word_count

            if "results" in st.session_state:

                score = st.session_state["score"]
                results = st.session_state["results"]
                recommendations = st.session_state["recommendations"]

                st.markdown("## 📊 Результаты анализа")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Предварительная оценка",
                    f"{score}/100"
                )

                col2.metric(
                    "Обнаружено разделов",
                    f"{sum(r['found'] for r in results)}/10"
                )

                st.progress(score / 100)

                st.markdown("### 📋 Проверка структуры")

                for result in results:
                    if result["found"]:
                        st.success(
                            "✅ " + result["name"] + " — обнаружено"
                        )
                    else:
                        st.warning(
                            "⚠️ " + result["name"] + " — не обнаружено"
                        )

                st.markdown("### 💡 Рекомендации")

                if recommendations:
                    for recommendation in recommendations:
                        st.write("• " + recommendation)
                else:
                    st.success(
                        "Все проверяемые элементы структуры обнаружены."
                    )

                # REPORT
                report = f"""
PROJECTCHECK AI
ОТЧЁТ О ПРОВЕРКЕ УЧЕБНОГО ПРОЕКТА

Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}
Файл: {st.session_state['filename']}

Количество слов: {st.session_state['word_count']}
Предварительная оценка: {score}/100

РЕЗУЛЬТАТЫ ПРОВЕРКИ:
"""

                for result in results:
                    status = (
                        "Обнаружено"
                        if result["found"]
                        else "Не обнаружено"
                    )
                    report += f"\n{result['name']}: {status}"

                report += "\n\nРЕКОМЕНДАЦИИ:\n"

                for recommendation in recommendations:
                    report += "\n- " + recommendation

                report += """
                
ПРИМЕЧАНИЕ:
Оценка является демонстрационной и основана
на поиске ключевых слов в документе.
Она не является экспертной оценкой по ГОСТу.
"""

                st.divider()

                st.download_button(
                    label="📥 СКАЧАТЬ ОТЧЁТ",
                    data=report.encode("utf-8"),
                    file_name="ProjectCheck_Report.txt",
                    mime="text/plain",
                    use_container_width=True
                )

                st.info(
                    "Это демонстрационный алгоритм проверки структуры. "
                    "Полноценный ИИ-анализ содержания и проверка "
                    "соответствия ГОСТу будут добавлены отдельно."
                )

    except Exception as error:
        st.error(f"Ошибка обработки документа: {error}")

else:
    st.info("👆 Загрузите PDF или DOCX, чтобы начать проверку.")

st.divider()

st.markdown("""
<center>
<b>ProjectCheck AI</b><br>
Интеллектуальная система анализа учебных проектов<br>
2026
</center>
""", unsafe_allow_html=True)
