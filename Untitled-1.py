#!/usr/bin/env python
# coding: utf-8

# In[232]:

#bib utilisés
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt 
import seaborn as sns

# Optimisation : accelerer le chargement des données
@st.cache_data
def load_data():
 return  pd.read_csv("Mental Health in Tech Survey Analysis.csv")
df = load_data()


source = st.selectbox("Choisir la source",["Dataset du projet", "Importer un fichier CSV"])
#1ere option : data par defaut Mental Health in Tech Survey Analysis 
if source == "Dataset du projet":
    df = load_data()
    st.success("Dataset du projet chargé ")

else:#2eme option : importation d'une autre data 
    uploaded_file = st.file_uploader("Importer votre fichier CSV", type="csv")#importer un autre dataset (fichier csv)

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success("Fichier importé avec succès ")
    else:
        st.warning("Veuillez importer un fichier pour continuer")
        st.stop()#arrête l’exécution 


# Forcer l'affichage de TOUTES les colonnes
pd.set_option('display.max_columns', None)


st.title("Mental Health in Tech Dashboard")
st.header("Analyse des employés dans la tech")
st.markdown("Dashboard interactif réalisé par Doua et Asma")

st.subheader("Aperçu du dataset")
st.write(df.head())
st.write("Taille de le DataFrame :")
st.write(df.shape)

st.write("Types de données dans le DataFrame :")
df.dtypes


# Convertir la colonne "Timestamp" en format datetime 
df["Timestamp"]=pd.to_datetime(df["Timestamp"])

#valeur NULL
st.write("Nombre de valeurs manquantes par colonne :")
st.write(df.isnull().sum()) 
df["self_employed"]=df["self_employed"].fillna(df["self_employed"].mode()[0])
df["work_interfere"]=df["work_interfere"].fillna(df["work_interfere"].mode()[0])
df.drop(columns=["comments"], inplace=True)#colonne contient 87% de NaN n'est pas utile pour notre analyse
df.drop(columns=["state"], inplace=True)


df.duplicated().sum()


st.write("Statistiques descriptives ")


st.write(df.describe(include=["object"]))


df=df[(df["Age"]>=18)&(df["Age"]<=100)]


df["Gender"].value_counts()#il y a des valeurs aberrantes dans la colonne
male   = ['male','m','Male','man','cis male','cis man','mal','make','malr',
          'maile','mail','msle','male-ish','male (cis)','male ','M','Make','Cis Male','Man','Male-ish','something kinda male? ','Mal','Male (CIS) ','Malr','Cis Man']

df.loc[df["Gender"].isin(male), "Gender"] = "Male"
df.loc[~df["Gender"].isin(male), "Gender"] = "Female"
df["Gender"].value_counts()


#filtre
st.info("Utilisez les filtres à gauche pour explorer les données")
st.sidebar.header("Filtres après nettoyage de la dataframe")

#filtre par age (selectbox)'
gender = st.sidebar.selectbox("Choisir le genre", options = ["Tous"] + list(df["Gender"].unique()))
if gender != "Tous":
    df = df[df["Gender"] == gender]

#filtre par pays et age 
country = st.sidebar.multiselect("Pays",df["Country"].unique(),default=df["Country"].unique())
age = st.sidebar.slider("Age",int(df["Age"].min()),int(df["Age"].max()),(18,60))
df = df[(df["Country"].isin(country))&(df["Age"].between(age[0], age[1]))]

#chercher un payer est afficher analyser uniquement la data de se pays
st.sidebar.subheader("Recherche")
search_country = st.sidebar.text_input("Rechercher un pays")
if search_country != "":
    df = df[df["Country"].str.contains(search_country, case=False)]

st.write("après nettoyage de la dataframe :")
st.write(df)


st.title("Analyse de la Data")

# Mise en page sous forme de 2 tableau tab1 concerne Démographie (Distribution d'âge et pays) et tab2 concerne troubles mentaux sur le travail
tab1, tab2= st.tabs(["Démographie","Travail"])
with tab1:
    #le profil démographique des répondants du dataset
    st.subheader("Distribution d'âge des répondants :")
    fig, ax = plt.subplots()
    ax.hist(df["Age"], rwidth=1.5, edgecolor="black")
    ax.set_xlabel("Age")
    ax.set_ylabel("nombre de répondants")
    ax.set_title("histogramme de la distribution d'âge des répondants")
    st.pyplot(fig)

    st.subheader("Top 10 des pays d'origine des répondants :")
    st.bar_chart(df["Country"].value_counts().head(10))
with tab2:
    #Impact des troubles mentaux sur le travail
    st.write("Impact des troubles mentaux sur le travail :")
    counts=df["work_interfere"].value_counts()  
    fig, ax = plt.subplots()
    ax.bar(counts.index, counts.values)
    ax.set_xlabel("Fréquence d'interférence du travail")
    ax.set_ylabel("Nombre de répondants")
    ax.set_title("Fréquence d'interférence du travail avec la santé mentale")
    ax.set_xticklabels(counts.index, rotation=0, ha="right")
    st.pyplot(fig)


#savoir quel genre a le plus recours au traitement
st.write("Quel genre a le plus recours au traitement :")
df2=df[df["treatment"]=="Yes"]
df_n=df2["Gender"].value_counts()
fig, ax = plt.subplots()
ax.pie(df_n, labels=df_n.index, autopct="%1.1f%%")
ax.set_title("Répartition par genre pour le traitement")
st.pyplot(fig)
if st.button("Conclusion genre", key="c1"): #on ajoute un key pour chaque bouton (key est comme un id du bouton)
    top_gender = df_n.idxmax() #idmax=la catégorie qui a la plus grande valeur
    pourcentage= round((df_n.max()/df_n.sum())*100,1)
    st.success(f"Les {top_gender} consultent le plus ({pourcentage}%)")# le f signifie que cette phrase contient des variables


#Influence des Antécédents Familiaux sur la Recherche de Traitement
st.write("Influence des antécédents familiaux sur la recherche de traitement :")
ct = pd.crosstab(df["family_history"], df["treatment"]) 
fig, ax = plt.subplots()
ct.plot(kind="bar", ax=ax)
ax.set_title("Influence des antécédents familiaux sur la recherche de traitement")
ax.set_ylabel("Nombre de répondants")
ax.set_xlabel("Antécédents familiaux")
ax.tick_params(axis='x', rotation=0)
st.pyplot(fig)
if st.button("Conclusion antécédents familiaux", key="c2"):
    pct_family = round((ct.loc["Yes","Yes"] / ct.loc["Yes"].sum()) * 100, 1)
    st.info(f"{pct_family}% des personnes avec antécédents familiaux cherchent un traitement")


#possibilité de discuter de la santé mentale avec les collègues
st.write("Possibilité de discuter de la santé mentale avec les collègues :")
df3=df["coworkers"].value_counts()
fig, ax = plt.subplots()
ax.pie(df3,labels=df3.index,autopct="%1.1f%%",startangle=90)
ax.set_title("Discussion de la santé mentale avec les collègues")
ax.axis("equal")  # pour un cercle parfait
st.pyplot(fig)
if st.button("Conclusion collègues", key="c3"):
    top_value = df3.idxmax()
    pct = round((df3.max()/df3.sum())*100,1)
    st.warning(f"La réponse la plus fréquente est : {top_value} ({pct}%)")



# In[253]:

st.write("Impact de l'observation sur la peur individuelle :")
import seaborn as sns
fig, ax = plt.subplots()
sns.countplot(data=df,x='obs_consequence',hue='mental_health_consequence',ax=ax)
ax.set_title("Impact de l'observation sur la peur individuelle")
ax.set_xlabel("A déjà observé des conséquences négatives pour des collègues")
ax.set_ylabel("Nombre de répondants")
ax.legend(title="Peur de conséquences pour soi-même")
st.pyplot(fig)
if st.button("Conclusion peur des conséquences", key="c4"):
    fear_yes = df[df["mental_health_consequence"]=="Yes"].shape[0]
    pct = round((fear_yes/len(df))*100,1)
    st.error(f"{pct}% des employés ont peur des conséquences négatives.")


st.write("Connaissance des options de soins lorsque les benefits sont disponibles :")
df_gap=df[df["benefits"]=="Yes"]
df_d=df_gap["care_options"].value_counts()
fig, ax = plt.subplots()
ax.pie(df_d,labels=df_d.index,autopct="%1.1f%%",startangle=90)
ax.set_title("Connaissance des options de soins quand benefits = Yes")
ax.axis("equal")
st.pyplot(fig)
# afficher les valeurs
st.write("Détails :")
st.write(df_d)


#Taux de recours au traitement
st.write("Taux de recours au traitement :")
counts = df["treatment"].value_counts()
labels = ["A consulté (Yes)", "N'a pas consulté (No)"]
fig, ax = plt.subplots()
ax.pie(counts, labels=labels, autopct="%1.1f%%")
ax.set_title("Taux de recours au traitement")
st.pyplot(fig)

#conclusion concernant le taux de traitement
taux = round((df["treatment"] == "Yes").sum() / len(df) * 100, 1) #pourcentage des employé qui consulte pour la santé mentale
if st.button("Afficher conclusion concernant le taux de traitement"):
    if taux > 50:
        st.success("La majorité d'employés consulte pour la santé mentale")
    else:
        st.warning("Beaucoup d'employés ne cherchent pas d'aide")


#KPI
st.header("Indicateurs clés")
col1,col2,col3 = st.columns(3)
col1.metric("Répondants", len(df))
col2.metric("Age moyen", round(df["Age"].mean(),1))
col3.metric("Taux de traitement", str(taux)+" %")


#bouton telechargement de la data version clean
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("Télécharger les données nettoyées", csv, "clean_data.csv") 
