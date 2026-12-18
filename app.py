import streamlit as st
 
st.set_page_config(
    page_title="Le Grand Quiz",
    page_icon="🎯"
)
 
# Questions du quiz
questions = [
    {
        "question": "Quelle est la capitale de l'Australie ?",
        "options": ["Sydney", "Melbourne", "Canberra"],
        "reponse": "Canberra"
    },
    {
        "question": "Combien de continents existe-t-il selon le modèle à 7 continents ?",
        "options": ["5", "6", "7"],
        "reponse": "7"
    },
    {
        "question": "Qui a peint La Joconde ?",
        "options": ["Picasso", "Léonard de Vinci", "Monet"],
        "reponse": "Léonard de Vinci"
    },
    {
        "question": "Quelle planète est surnommée la planète rouge ?",
        "options": ["Mars", "Vénus", "Jupiter"],
        "reponse": "Mars"
    },
    {
        "question": "Quel langage utilise-t-on ici ?",
        "options": ["Java", "Python", "C++"],
        "reponse": "Python"
    }
]
 
st.title("🎯 Le Grand Quiz")
 
st.write("Bienvenue ! Teste tes connaissances.")
 
# Formulaire
with st.form("quiz_form"):
 
    prenom = st.text_input("Quel est ton prénom ?")
 
    reponses = []
 
    for i, q in enumerate(questions):
 
        st.subheader(f"Question {i+1}")
 
        reponse = st.radio(
            q["question"],
            options=q["options"],
            index=None,
            key=f"question_{i}"
        )
 
        reponses.append(reponse)
 
    envoyer = st.form_submit_button("Valider mes réponses")
 
# Calcul du score
if envoyer:
 
    if not prenom.strip():
        st.warning("Entre ton prénom !")
 
    elif any(r is None for r in reponses):
        st.warning("Réponds à toutes les questions !")
 
    else:
 
        score = 0
 
        for i, q in enumerate(questions):
 
            if reponses[i] == q["reponse"]:
                score += 1
 
        st.success(
            f"Bravo {prenom} ! Ton score est de "
            f"{score}/{len(questions)}"
        )
 
        st.balloons()
