import math
import time
import uuid
import html
import textwrap

import pandas as pd
import streamlit as st

from questions import QUESTIONS

from database import (
    enregistrer_participation,
    enregistrer_reponses,
    recuperer_classement,
    recuperer_participants_existants,
    supprimer_reponses
)



# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Mon super quizz",
    page_icon="🎯",
    layout="centered"
)

DUREE_QUESTION = 30


st.title("🎯 Quiz de départ 🫡")


# ==================================================
# INITIALISATION
# ==================================================

valeurs_initiales = {
    "phase": "accueil",
    "prenom": "",
    "question_index": 0,
    "score": 0,
    "reponses": [],
    "debut_question": None,
    "deadline": None,
    "participation_id": None,
    "participation_enregistree": False,
    "resultats_enregistres": False,
    "reponses_supprimees": False
}

for cle, valeur in valeurs_initiales.items():

    if cle not in st.session_state:

        if isinstance(valeur, list):
            st.session_state[cle] = valeur.copy()
        else:
            st.session_state[cle] = valeur


# ==================================================
# FONCTIONS
# ==================================================

def calculer_points(correcte, temps_reponse):

    if not correcte:
        return 0

    points = 1000 - (
        900 * temps_reponse / DUREE_QUESTION
    )

    return max(
        100,
        min(1000, round(points))
    )


def demarrer_question():

    st.session_state.debut_question = time.time()

    st.session_state.deadline = (
        st.session_state.debut_question
        + DUREE_QUESTION
    )

    st.session_state.phase = "question"


def demarrer_quiz(prenom):

    st.session_state.prenom = prenom.strip()
    st.session_state.question_index = 0
    st.session_state.score = 0
    st.session_state.reponses = []

    st.session_state.participation_id = str(uuid.uuid4())

    st.session_state.participation_enregistree = False
    st.session_state.resultats_enregistres = False

    demarrer_question()


def valider_reponse(reponse, hors_delai=False):

    if st.session_state.phase != "question":
        return

    index = st.session_state.question_index
    question = QUESTIONS[index]

    temps_reponse = (
        time.time()
        - st.session_state.debut_question
    )

    if temps_reponse >= DUREE_QUESTION:
        hors_delai = True

    temps_reponse = min(
        DUREE_QUESTION,
        max(0, temps_reponse)
    )

    correcte = (
        not hors_delai
        and reponse == question["reponse"]
    )

    points = calculer_points(
        correcte,
        temps_reponse
    )

    resultat = {
        "question_id": question["id"],
        "reponse_utilisateur": (
            None if hors_delai else reponse
        ),
        "bonne_reponse": question["reponse"],
        "correcte": correcte,
        "hors_delai": hors_delai,
        "temps_reponse": round(temps_reponse, 2),
        "points": points
    }

    st.session_state.reponses.append(resultat)
    st.session_state.score += points

    st.session_state.phase = "correction"


def question_suivante():

    st.session_state.question_index += 1

    if st.session_state.question_index >= len(QUESTIONS):
        st.session_state.phase = "resultats"
    else:
        demarrer_question()


def calculer_statistiques():

    total = len(QUESTIONS)

    bonnes = sum(
        1
        for r in st.session_state.reponses
        if r["correcte"]
    )

    pourcentage = (
        bonnes / total * 100
        if total > 0 else 0
    )

    temps_total = sum(
        r["temps_reponse"]
        for r in st.session_state.reponses
    )

    return {
        "total_questions": total,
        "nb_bonnes_reponses": bonnes,
        "pourcentage": pourcentage,
        "temps_total": temps_total,
        "score": st.session_state.score
    }


# ==================================================
# SAUVEGARDE SUPABASE
# ==================================================

def sauvegarder_resultats():

    if st.session_state.resultats_enregistres:
        return

    stats = calculer_statistiques()

    participation = {
        "id": st.session_state.participation_id,
        "prenom": st.session_state.prenom,
        "score": stats["score"],
        "total_questions": stats["total_questions"],
        "nb_bonnes_reponses": stats["nb_bonnes_reponses"]
    }

    if not st.session_state.participation_enregistree:

        enregistrer_participation(participation)

        st.session_state.participation_enregistree = True

    reponses = [
        {
            **r,
            "participation_id": st.session_state.participation_id
        }
        for r in st.session_state.reponses
    ]

    if reponses:
        enregistrer_reponses(reponses)

    st.session_state.resultats_enregistres = True


# ==================================================
# PAGE ACCUEIL
# ==================================================

if st.session_state.phase == "accueil":

    st.info(
        "⏱️ Tu disposes de 30 secondes "
        "pour répondre à chaque question."
    )

    st.markdown(
        '''
        Bienvenue dans ce petit quiz de départ. Les règles sont simple : il faut répondre correctement et le plus vite possible pour engranger le plus de points. \\
        Les questions portent sur des sujets qui peuvent m'occuper à mes heures perdues, comme :
        
        - Le sport 🏉(beaucoup de questions rubgy)
        - La musique 🎹 (malgrè un tout petit niveau, il m'arrive parfois de faire un peu de piano)
        - L'astronomie ⚛️ (ce n'est pas vraiment une passion, mais je trouve fascinant le côté contre-intuitif de certaines théories)
        - Les mangas ⛩️ (un véritable otaku)
        - Les voyages ✈️ (avec un petit focus sur le Pérou, que j'ai eu la chance de visiter cette année)
        

        Pour des soucis d'application peu robuste 😅, **je vous demande de ne participer qu'une fois**, sauf en cas de bug du lien. Je vous demande également de bien aller jusqu'au bout du quiz une fois que vous l'aurez commencé (sinon, il faut recommencer depuis le début, car les résultats ne sont pas sauvegardés).
        \\
        À la fin du quiz, vous pourrez voir votre classement et le gagnant remportera une petite récompense à mon retour, début janvier. 
        
        Encore merci pour cette (presque) année passée à vos cotés. J'espère que ce quiz vous plaira. 

        Bon courage !

        '''
    )

    # Saisie libre du prénom
    prenom = st.text_input(
        "Entre ton prénom",
        placeholder="Exemple : Clément",
        max_chars=30
    )

    if st.button(
        "🚀 Commencer le quiz",
        use_container_width=True
    ):

        # Nettoyage du prénom
        prenom = prenom.strip()

        if not prenom:

            st.warning(
                "Merci de renseigner ton prénom."
            )

        elif not QUESTIONS:

            st.error(
                "Aucune question n'est configurée."
            )

        else:

            try:

                # Vérifier si le prénom existe déjà
                participants_existants = (
                    recuperer_participants_existants()
                )

                # Comparaison sans tenir compte
                # des majuscules/minuscules
                prenoms_existants = [
                    p.strip().casefold()
                    for p in participants_existants
                ]

                if prenom.casefold() in prenoms_existants:

                    st.error(
                        "Ce prénom a déjà participé au quiz. "
                        "Tu ne peux pas rejouer."
                    )

                else:

                    demarrer_quiz(prenom)
                    st.rerun()

            except Exception as e:

                st.error(
                    "Impossible de vérifier les participants : "
                    f"{e}"
                )


# ==================================================
# QUESTIONS
# ==================================================

@st.fragment(run_every="1s")
def afficher_question():

    index = st.session_state.question_index
    question = QUESTIONS[index]

    st.progress(index / len(QUESTIONS))

    st.subheader(
        f"Question {index + 1}/{len(QUESTIONS)}"
    )

    st.markdown(
        f"### {question['question']}"
    )

    if st.session_state.phase == "question":

        restant = max(
            0,
            math.ceil(
                st.session_state.deadline - time.time()
            )
        )

        if restant == 0:

            valider_reponse(None, hors_delai=True)
            st.rerun()

        st.metric(
            "⏱️ Temps restant",
            f"{restant} secondes"
        )

        st.progress(restant / DUREE_QUESTION)

        reponse = st.radio(
            "Choisis une réponse :",
            question["options"],
            index=None,
            key=f"question_{index}"
        )

        if st.button(
            "✅ Valider ma réponse",
            disabled=reponse is None,
            use_container_width=True
        ):

            valider_reponse(reponse)
            st.rerun()

    elif st.session_state.phase == "correction":

        resultat = st.session_state.reponses[-1]

        if resultat["hors_delai"]:
            st.warning("⏰ Temps écoulé !")

        elif resultat["correcte"]:
            st.success("✅ Bonne réponse !")

        else:
            st.error("❌ Mauvaise réponse !")

        st.info(
            f"💡 Bonne réponse : {question['reponse']}"
        )

        explication = question.get("explication", "")

        if explication:
            st.write(explication)

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "⏱️ Temps",
                f"{resultat['temps_reponse']:.2f} s"
            )

        with col2:
            st.metric(
                "🏆 Points",
                resultat["points"]
            )

        st.metric(
            "Score cumulé",
            f"{st.session_state.score} pts"
        )

        if st.button(
            "➡️ Question suivante",
            use_container_width=True
        ):

            question_suivante()
            st.rerun()


if st.session_state.phase in ["question", "correction"]:
    afficher_question()


# ==================================================
# RÉSULTATS
# ==================================================

if st.session_state.phase == "resultats":

    st.header("🏆 Résultats du quiz")

    stats = calculer_statistiques()

    st.success(
        f"Bravo {st.session_state.prenom} ! "
        "Tu as terminé le quiz !"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "✅ Bonnes réponses",
            f"{stats['nb_bonnes_reponses']}/{stats['total_questions']}"
        )

    with col2:
        st.metric(
            "🏆 Score",
            f"{stats['score']} pts"
        )

    with col3:
        st.metric(
            "📊 Réussite",
            f"{stats['pourcentage']:.0f}%"
        )

    st.metric(
        "⏱️ Temps total",
        f"{stats['temps_total']:.2f} secondes"
    )

    # ----------------------------------------------
    # ENREGISTREMENT
    # ----------------------------------------------

    if not st.session_state.resultats_enregistres:

        try:
            sauvegarder_resultats()

            st.success(
                "💾 Résultats enregistrés !"
            )

        except Exception as e:

            st.error(
                f"Erreur d'enregistrement : {e}"
            )

            if st.button("🔄 Réessayer"):
                st.rerun()

            st.stop()

    # ----------------------------------------------
    # DÉTAIL DES RÉPONSES
    # ----------------------------------------------

    st.subheader("📋 Détail des réponses")

    df_reponses = pd.DataFrame(
        st.session_state.reponses
    )

    if not df_reponses.empty:

        df_reponses["résultat"] = (
            df_reponses["correcte"]
            .map({
                True: "✅ Correct",
                False: "❌ Incorrect"
            })
        )

        df_affichage = df_reponses[[
            "question_id",
            "résultat",
            "temps_reponse",
            "points"
        ]].copy()

        df_affichage.columns = [
            "Question",
            "Résultat",
            "Temps (s)",
            "Points"
        ]

        st.dataframe(
            df_affichage,
            hide_index=True,
            use_container_width=True
        )

    # ==================================================
    # CLASSEMENT GÉNÉRAL
    # ==================================================

    st.subheader("🏅 Classement général")

    try:

        classement = recuperer_classement()

        df = pd.DataFrame(classement)

        if df.empty:
            st.info("Aucun classement disponible.")

        else:

            df = df.sort_values(
                by=["score", "prenom"],
                ascending=[False, True]
            ).reset_index(drop=True)

            df["position"] = (
                df["score"]
                .rank(method="min", ascending=False)
                .astype(int)
            )

            # Position du joueur
            joueur = df[
                df["id"] == st.session_state.participation_id
            ]

            if not joueur.empty:

                position = int(
                    joueur.iloc[0]["position"]
                )

                st.success(
                    f"🎉 Tu es actuellement "
                    f"n°{position} au classement !"
                )

    ##### indentation 

        # ==========================================
        # NETTOYAGE DES RÉPONSES
        # ==========================================

        if (
            st.session_state.resultats_enregistres
            and not st.session_state.reponses_supprimees
        ):

            try:

                supprimer_reponses(
                    st.session_state.participation_id
                )

                st.session_state.reponses_supprimees = True

            except Exception as e:

                st.warning(
                    "Le classement est enregistré, "
                    "mais le nettoyage des réponses "
                    f"a échoué : {e}"
                )
            
            # ------------------------------------------
            # PODIUM
            # ------------------------------------------

            st.markdown("### 🏆 Le podium")

            top3 = df.head(3).to_dict("records")

            if len(top3) == 3:

                podium = [
                    top3[1],
                    top3[0],
                    top3[2]
                ]

                medailles = ["🥈", "🥇", "🥉"]

                couleurs = [
                    "#C0C0C0",
                    "#FFD700",
                    "#CD7F32"
                ]

            else:

                podium = top3

                medailles = ["🥇", "🥈", "🥉"]

                couleurs = [
                    "#FFD700",
                    "#C0C0C0",
                    "#CD7F32"
                ]

            colonnes = st.columns(len(podium), gap="small")

            for i, participant in enumerate(podium):

                prenom = html.escape(
                    str(participant["prenom"])
                )

                score = int(participant["score"])

                bonnes = int(
                    participant.get(
                        "nb_bonnes_reponses", 0
                    )
                )

                # Hauteur des marches
                hauteur = [210, 280, 180][i]

                # Espace supérieur pour aligner les cartes en bas
                espace = 280 - hauteur

                carte = textwrap.dedent(f"""
                    <div style="
                        height: {hauteur}px;
                        box-sizing: border-box;
                        background-color: {couleurs[i]};
                        border-radius: 18px;
                        padding: 15px 8px;
                        text-align: center;
                        color: #222222;
                        display: flex;
                        flex-direction: column;
                        justify-content: center;
                        align-items: center;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                        width: 100%;
                    ">

                        <div style="font-size:42px;">
                            {medailles[i]}
                        </div>

                        <h3 style="
                            color: #222222;
                            margin: 8px 0;
                            font-size: 20px;
                            overflow-wrap: anywhere;
                        ">
                            {prenom}
                        </h3>

                        <h2 style="
                            color: #222222;
                            margin: 5px 0;
                            font-size: 24px;
                        ">
                            {score} pts
                        </h2>

                        <p style="
                            color: #222222;
                            font-size: 13px;
                            margin: 5px 0;
                        ">
                            ✅ {bonnes} bonnes réponses
                        </p>

                    </div>
                """)

                with colonnes[i]:

                    with colonnes[i]:

                        st.html(
                            f'<div style="height:{espace}px;"></div>'
                        )

                        st.html(carte)


    except Exception as e:

        st.error(
            f"Impossible de charger le classement : {e}"
        )