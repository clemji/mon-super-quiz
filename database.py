import streamlit as st
from supabase import create_client


# ==========================================
# CONNEXION SUPABASE
# ==========================================

@st.cache_resource
def get_supabase():

    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SERVICE_KEY"]
    )


# ==========================================
# ENREGISTRER UNE PARTICIPATION
# ==========================================

def enregistrer_participation(participation):

    supabase = get_supabase()

    return (
        supabase.table("participations")
        .upsert(
            participation,
            on_conflict="id"
        )
        .execute()
    )


# ==========================================
# ENREGISTRER LES RÉPONSES
# ==========================================

def enregistrer_reponses(reponses):

    supabase = get_supabase()

    return (
        supabase.table("reponses")
        .upsert(
            reponses,
            on_conflict="participation_id,question_id"
        )
        .execute()
    )


# ==========================================
# RÉCUPÉRER LE CLASSEMENT
# ==========================================

def recuperer_classement():

    supabase = get_supabase()

    return (
        supabase.table("participations")
        .select(
            "id, prenom, score, "
            "total_questions, nb_bonnes_reponses"
        )
        .order(
            "score",
            desc=True
        )
        .execute()
        .data
    )


# ==========================================
# RÉCUPÉRER LES PARTICIPANTS EXISTANTS
# ==========================================

def recuperer_participants_existants():

    supabase = get_supabase()

    resultat = (
        supabase.table("participations")
        .select("prenom")
        .execute()
    )

    return [
        ligne["prenom"]
        for ligne in resultat.data
    ]


# ==========================================
# SUPPRIMER LES RÉPONSES D'UN PARTICIPANT
# ==========================================

def supprimer_reponses(participation_id):

    supabase = get_supabase()

    return (
        supabase.table("reponses")
        .delete()
        .eq("participation_id", participation_id)
        .execute()
    )