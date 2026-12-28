"""
Bot Discord "tout-en-un" pour un serveur d'échange de BOTS DISCORD.

  /setup   -> VIDE le serveur (supprime tous les salons) puis reconstruit
              tout : rôles, catégories, salons, vocaux, textes d'accueil,
              questionnaire, tickets, et règle les paramètres du serveur.
              Réservé au PROPRIÉTAIRE. Demande confirmation.

  Arrivée d'un membre (salon "commence-ici") :
  il accepte le règlement, se présente, répond aux questions (tu sais coder ?
  tu fais des bots ? quels langages ?...). Chaque réponse donne un rôle, et le
  reste du serveur s'ouvre à la fin.

  Publier un bot (salon "publier-mon-bot") :
  un membre remplit un formulaire -> un modérateur accepte ou refuse -> le bot
  apparaît dans "bots-communauté". Si c'est un fondateur, ça va directement
  dans "mes-bots".

  Labo privé (bots, API, sites, cyber, fichiers) : modérateurs + fondateurs.

  Modération :
  /clear /kick /ban /mute /unmute /warn /unwarn /annonce

/!\\ Ce fichier ne doit PAS s'appeler discord.py. Garde-le sous le nom serveur.py.

Installation :  python -m pip install -U discord.py
Lancement    :  python serveur.py
                Le token est demandé à CHAQUE lancement et n'est jamais enregistré.
"""

import asyncio
import sys
from datetime import timedelta

import discord
from discord import app_commands

# ============================================================
#  RÉGLAGE PRINCIPAL
# ============================================================
# True  = un nouveau ne voit que l'accueil tant qu'il n'a pas répondu aux questions.
# False = tout le monde voit les salons publics tout de suite.
ACCES_APRES_INTRO = True

COULEUR = 0x5865F2

# ============================================================
#  RÔLES  (clé, nom, couleur, hoist, type de permissions)
#  Du plus haut au plus bas.
# ============================================================
ROLES = [
    ("fondateur",   "👑 Fondateur",         0xF1C40F, True,  "admin"),
    ("cofondateur", "💎 Co-Fondateur",      0xE91E63, True,  "admin"),
    ("admin",       "⚡ Administrateur",     0xE67E22, True,  "admin"),
    ("responsable", "🔧 Responsable",       0xD35400, True,  "admin"),
    ("mod",         "🛡️ Modérateur",        0x3498DB, True,  "mod"),
    ("modjr",       "🔰 Modérateur Junior", 0x5DADE2, True,  "mod"),
    ("staff",       "🎀 Staff",             0x9B59B6, True,  "staff"),
    ("helper",      "🤝 Helper",            0xA569BD, True,  "staff"),
    ("animateur",   "🎉 Animateur",         0xF39C12, True,  "normal"),
    ("bots",        "🤖 Bots",              0x607D8B, True,  "normal"),
    ("createur",    "🏅 Créateur de Bots",  0x00D9A3, True,  "normal"),
    ("booster",     "🚀 Booster",           0xFF73FA, True,  "normal"),
    ("vip",         "💠 VIP",               0x1ABC9C, True,  "normal"),
    ("actif",       "🌟 Membre Actif",      0x2ECC71, True,  "normal"),
    ("membre",      "🌱 Membre",            0x95A5A6, True,  "normal"),
    ("warn1",       "⚠️ Avertissement 1",   0xF7DC6F, False, "normal"),
    ("warn2",       "⚠️ Avertissement 2",   0xE67E22, False, "normal"),
    ("warn3",       "⛔ Avertissement 3",   0xC0392B, False, "normal"),
]

CLES_STAFF = ["helper", "staff", "modjr", "mod", "responsable", "admin", "cofondateur", "fondateur"]
CLES_MOD = ["modjr", "mod", "responsable", "admin", "cofondateur", "fondateur"]
CLES_FONDATEUR = ["cofondateur", "fondateur"]

NOM_ROLE = {cle: nom for (cle, nom, *_reste) in ROLES}

# Les 3 niveaux d'avertissement, dans l'ordre.
NIVEAUX_WARN = [NOM_ROLE["warn1"], NOM_ROLE["warn2"], NOM_ROLE["warn3"]]

ROLE_NOTIF_ANNONCES = "🔔 Notif Annonces"
ROLE_NOTIF_BOTS = "🔔 Notif Nouveaux Bots"

# ============================================================
#  QUESTIONS D'ARRIVÉE  (chaque réponse = un rôle, créé automatiquement)
#  choix = (emoji, réponse affichée, nom du rôle, couleur)
#  multi = True : plusieurs réponses possibles. 25 choix maximum par question.
# ============================================================
QUESTIONS = [
    {
        "titre": "💻 Est-ce que tu sais coder ?", "multi": False,
        "choix": [
            ("🐣", "Non, pas encore", "🐣 Pas encore codeur", 0xBDC3C7),
            ("📗", "Un peu, je débute", "📗 Codeur Débutant", 0x58D68D),
            ("📘", "Oui, je me débrouille", "📘 Codeur Intermédiaire", 0x5DADE2),
            ("📕", "Oui, je suis à l'aise", "📕 Codeur Avancé", 0xEC7063),
        ],
    },
    {
        "titre": "🤖 Est-ce que tu sais faire des bots Discord ?", "multi": False,
        "choix": [
            ("🙈", "Non, je veux surtout en utiliser", "🙈 Utilisateur de Bots", 0xAEB6BF),
            ("🌱", "J'apprends en ce moment", "🔩 Apprenti Bot Maker", 0xF8C471),
            ("🛠️", "Oui, j'en ai déjà fait", "🔨 Bot Maker", 0xAF7AC5),
            ("🧠", "Oui, j'en fais beaucoup", "🧠 Bot Maker Expert", 0xCB4335),
        ],
    },
    {
        "titre": "⌨️ Quels langages tu utilises ?", "multi": True,
        "choix": [
            ("🐍", "Python", "🐍 Python", 0x3776AB),
            ("🟨", "JavaScript / Node.js", "🟨 JavaScript", 0xF7DF1E),
            ("🟦", "TypeScript", "🟦 TypeScript", 0x3178C6),
            ("🌐", "HTML / CSS", "🌐 HTML-CSS", 0xE34F26),
            ("🐘", "PHP", "🐘 PHP", 0x777BB4),
            ("☕", "Java / Kotlin", "☕ Java-Kotlin", 0xB07219),
            ("🎯", "C / C++ / C#", "🎯 Famille C", 0x00599C),
            ("🦀", "Rust / Go", "🦀 Rust-Go", 0xDEA584),
            ("🌙", "Lua", "🌙 Lua", 0x6C7AE0),
        ],
    },
    {
        "titre": "🔥 Qu'est-ce qui t'intéresse ?", "multi": True,
        "choix": [
            ("🤖", "Les bots Discord", "🤖 Fan de Bots", 0x5865F2),
            ("🔌", "Les API", "🔌 API", 0x16A085),
            ("🌍", "Les sites internet", "🌍 Sites Web", 0x2E86C1),
            ("🔐", "La cybersécurité", "🔐 Cyber", 0x1E8449),
            ("🎨", "Le design", "🎨 Design", 0xE84393),
            ("🧬", "L'intelligence artificielle", "🧬 IA", 0x8E44AD),
            ("🎮", "Les jeux vidéo", "🎮 Gamer", 0xD35400),
        ],
    },
    {
        "titre": "🎯 Pourquoi tu viens ici ?", "multi": True,
        "choix": [
            ("📤", "Partager mes bots", "📤 Partage ses Bots", 0x48C9B0),
            ("🔎", "Trouver des bots", "🔎 Cherche des Bots", 0x7FB3D5),
            ("📚", "Apprendre", "📚 Veut Apprendre", 0xF5B041),
            ("🤝", "Trouver une équipe", "👥 Cherche une Équipe", 0xEB984E),
            ("🆘", "Aider les autres", "💡 Aide les Autres", 0x82E0AA),
        ],
    },
    {
        "titre": "🔔 Pour quoi veux-tu être prévenu ?", "multi": True,
        "choix": [
            ("📢", "Les annonces", ROLE_NOTIF_ANNONCES, 0x99AAB5),
            ("🤖", "Les nouveaux bots publiés", ROLE_NOTIF_BOTS, 0x99AAB5),
            ("🎉", "Les events", "🔔 Notif Events", 0x99AAB5),
        ],
    },
]

# ============================================================
#  CATÉGORIES ET SALONS
#
#  acces : "tous"          = visible dès l'arrivée
#          "membres"       = visible après les questions (voir ACCES_APRES_INTRO)
#          liste de clés   = visible seulement par ces rôles
#
#  Pour rendre une zone privée publique (ou l'inverse), change juste "acces".
# ============================================================


def T(nom, sujet="", ro=False, ecrit=CLES_MOD):
    """Salon écrit. ro=True : lecture seule, sauf pour les rôles listés dans 'ecrit'."""
    return {"nom": nom, "sujet": sujet, "ro": ro, "ecrit": ecrit}


def V(nom, limite=0):
    """Salon vocal. limite=0 : pas de limite de places."""
    return {"nom": nom, "limite": limite}


S_BIENVENUE = "👋・bienvenue"
S_REGLEMENT = "📜・règlement"
S_COMMENCE = "✅・commence-ici"
S_ANNONCES = "📢・annonces"
S_ROLES = "🎭・rôles"
S_FAQ = "❓・faq"
S_TICKET = "🎫・ouvrir-un-ticket"
S_ARRIVEES = "🛬・arrivées"
S_PRESENTATIONS = "🙋・présentations"
S_GENERAL = "💬・général"
S_MES_BOTS = "👑・mes-bots"
S_BOTS_COMMU = "🤖・bots-communauté"
S_PUBLIER = "📤・publier-mon-bot"
S_AIDE_BOTS = "🆘・aide-bots"
S_VALIDATIONS = "📥・validations"
S_SANCTIONS = "🔨・sanctions"
S_LOGS = "📂・logs"
S_LABO_CYBER = "🔐・labo-cyber"
S_FICHIERS_CYBER = "📁・fichiers-cyber"
S_LABO_INFOS = "📌・infos-labo"
S_FONDATEURS = "👑・salon-fondateurs"
V_AFK = "🔇 AFK"
CAT_TICKETS = "🎫 ・ Tickets"

CATEGORIES = [
    {
        "nom": "🚀 ・ Bienvenue", "acces": "tous",
        "textuels": [
            T(S_BIENVENUE, "Découvre le serveur", ro=True),
            T(S_REGLEMENT, "À lire avant de participer", ro=True),
            T(S_COMMENCE, "Présente-toi et réponds aux questions pour ouvrir le serveur", ro=True),
        ],
        "vocaux": [],
    },
    {
        "nom": "🎫 ・ Support", "acces": "tous",
        "textuels": [T(S_TICKET, "Un problème ? Ouvre un ticket privé avec le staff", ro=True)],
        "vocaux": [],
    },
    {
        "nom": "📊 ・ Informations", "acces": "membres",
        "textuels": [
            T(S_ANNONCES, "Les annonces importantes", ro=True),
            T("📰・mises-à-jour", "Les nouveautés du serveur et des bots", ro=True),
            T("🎉・events", "Concours, défis de code et soirées", ro=True),
            T("📊・sondages", "Donne ton avis", ro=True),
            T(S_ROLES, "Change tes rôles quand tu veux", ro=True),
            T(S_FAQ, "Les questions fréquentes", ro=True),
            T("🤝・partenaires", "Nos serveurs partenaires", ro=True),
        ],
        "vocaux": [],
    },
    {
        "nom": "🤖 ・ Bots Discord", "acces": "membres",
        "textuels": [
            T(S_MES_BOTS, "Les bots créés par les fondateurs", ro=True, ecrit=CLES_FONDATEUR),
            T(S_BOTS_COMMU, "Les bots des membres, vérifiés par la modération", ro=True),
            T(S_PUBLIER, "Clique sur le bouton pour proposer ton bot", ro=True),
            T(S_AIDE_BOTS, "Ton bot ne marche pas ? Demande ici (ne colle JAMAIS ton token)"),
            T("💡・idées-de-bots", "Tu veux un bot qui n'existe pas encore ? Propose-le"),
            T("🐛・bugs-et-retours", "Signale un bug sur un bot du serveur"),
            T("🧪・tests-de-bots", "Teste les commandes des bots ici"),
        ],
        "vocaux": [V("🤖 Atelier Bots"), V("🧪 Démo de Bots")],
    },
    {
        "nom": "💻 ・ Coin des Codeurs", "acces": "membres",
        "textuels": [
            T("💻・discussion-dev", "Parle de code, tous langages"),
            T("🆘・aide-code", "Bloqué sur un bug ? Montre ton code et l'erreur"),
            T("🐍・python", "discord.py et tout le reste"),
            T("🟨・javascript", "discord.js, Node.js, TypeScript"),
            T("📚・tutoriels", "Partage de bons tutos et de la doc"),
            T("🚧・projets-en-cours", "Montre l'avancée de tes projets"),
            T("👥・cherche-équipe", "Trouve des gens pour ton projet"),
        ],
        "vocaux": [V("💻 Codage 1"), V("💻 Codage 2"), V("👥 Pair Programming", 2), V("🆘 Aide Vocale", 5)],
    },
    {
        "nom": "💬 ・ Discussion", "acces": "membres",
        "textuels": [
            T(S_ARRIVEES, "Les nouveaux membres", ro=True),
            T(S_PRESENTATIONS, "Les présentations de chacun"),
            T(S_GENERAL, "On parle de tout"),
            T("🗨️・blabla"), T("🎲・hors-sujet"), T("😂・memes"), T("📸・médias"),
            T("🎨・créations"), T("🐾・animaux"), T("🍔・bouffe"), T("🎵・partage-musique"),
            T("🤖・commandes-bots", "Les commandes de bots, c'est ici"),
        ],
        "vocaux": [],
    },
    {
        "nom": "🎮 ・ Gaming", "acces": "membres",
        "textuels": [
            T("🎮・gaming"), T("🔎・recherche-de-groupe"), T("🏆・classements"),
            T("🎬・clips"), T("🕹️・mini-jeux"),
        ],
        "vocaux": [V("🎮 Jeux 1"), V("🎮 Jeux 2"), V("🎮 Jeux 3")],
    },
    {
        "nom": "🔊 ・ Salons Vocaux", "acces": "membres",
        "textuels": [],
        "vocaux": [
            V("🔊 Général"), V("🔊 Général 2"), V("🎵 Musique"), V("💤 Chill"), V("📚 Travail"),
            V("🎤 Talk"), V("👤 Duo", 2), V("👥 Trio", 3), V("🧑‍🤝‍🧑 Squad", 4), V(V_AFK),
        ],
    },
    {
        # Zone d'échange réservée aux modérateurs et aux fondateurs.
        "nom": "🔬 ・ Labo Privé", "acces": CLES_MOD,
        "textuels": [
            T(S_LABO_INFOS, "Les règles du labo", ro=True, ecrit=CLES_FONDATEUR),
            T("🤖・labo-bots", "On construit et on échange nos bots Discord"),
            T("📦・fichiers-bots", "Codes sources et fichiers de bots"),
            T("🔌・labo-api", "API : idées, doc, exemples"),
            T("📦・fichiers-api", "Scripts et exemples d'API"),
            T("🌐・labo-sites", "Sites internet : idées, design, hébergement"),
            T("📦・fichiers-sites", "Codes sources de sites"),
            T(S_LABO_CYBER, "Cybersécurité : apprendre, se protéger, CTF"),
            T(S_FICHIERS_CYBER, "Cours, outils et scripts de cybersécurité"),
            T("🏴・ctf-et-défis", "Root-Me, TryHackMe, Hack The Box..."),
            T("🔗・ressources", "Liens utiles"),
        ],
        "vocaux": [V("🔬 Labo Bots"), V("🔌 Labo API & Sites"), V("🔐 Labo Cyber")],
    },
    {
        "nom": "🎀 ・ Staff", "acces": CLES_STAFF,
        "textuels": [
            T("🎀・salon-staff"), T("💬・discussion-staff"), T("📋・tâches"), T("📊・stats"),
        ],
        "vocaux": [V("🔊 Vocal Staff"), V("🔊 Réunion Staff")],
    },
    {
        "nom": "🛡️ ・ Modération", "acces": CLES_MOD,
        "textuels": [
            T("🛡️・salon-modérateurs"),
            T(S_VALIDATIONS, "Les bots proposés par les membres : accepte ou refuse"),
            T(S_LOGS, "Journal : tickets et publications"),
            T("🚨・signalements"),
            T(S_SANCTIONS, "Journal : kicks, bans, mutes et avertissements"),
        ],
        "vocaux": [V("🔊 Vocal Modérateurs")],
    },
    {
        "nom": "👑 ・ Fondateurs", "acces": CLES_FONDATEUR,
        "textuels": [T(S_FONDATEURS), T("🔒・projets-privés"), T("💰・partenariats")],
        "vocaux": [V("🔊 Vocal Fondateurs")],
    },
    {"nom": CAT_TICKETS, "acces": CLES_STAFF, "textuels": [], "vocaux": []},
]

# ============================================================
#  TEXTES POSTÉS AUTOMATIQUEMENT  (salon -> (titre, texte))
#  Écris [nom-du-salon] pour mettre un lien vers un salon.
# ============================================================
TEXTES = {
    S_BIENVENUE: (
        "👋 Bienvenue sur {serveur} !",
        "Ici on **crée, on partage et on teste des bots Discord**.\n\n"
        "🤖 **Découvre** les bots des fondateurs et ceux des membres\n"
        "📤 **Publie** ton propre bot pour le faire connaître\n"
        "🆘 **Demande de l'aide** quand ton code ne marche pas\n"
        "👥 **Trouve une équipe** pour tes projets\n"
        "🎙️ **Code en vocal** avec les autres\n\n"
        "**Comment entrer ?**\n"
        "**1.** Lis [" + S_REGLEMENT + "]\n"
        "**2.** Va dans [" + S_COMMENCE + "] et clique sur le bouton\n"
        "**3.** Présente-toi et réponds aux questions : tu reçois tes rôles tout de suite",
    ),
    S_REGLEMENT: (
        "📜 Règlement",
        "**1. Respect.** Pas d'insultes, de harcèlement ni de discrimination.\n"
        "**2. Pas de spam** ni de pub en salon ou en message privé.\n"
        "**3. Le bon salon** pour le bon sujet.\n"
        "**4. Pas de contenu choquant**, sexuel ou illégal.\n"
        "**5. Ne partage jamais un token**, un mot de passe ou une clé API, même le tien.\n"
        "**6. Les bots publiés doivent être honnêtes** : pas de vol de compte, de raid, de spam, "
        "ni de code caché.\n"
        "**7. Crédite les auteurs.** Ne fais pas passer le bot d'un autre pour le tien.\n"
        "**8. Cybersécurité :** uniquement pour apprendre et se protéger. Aucun virus, aucune donnée "
        "volée, aucune attaque sur un compte, un serveur ou un site sans l'accord de son propriétaire.\n"
        "**9. Écoute le staff.** Un désaccord ? Ouvre un ticket.\n\n"
        "Au 3e avertissement, tu es muet 24 h. Les "
        "[conditions de Discord](https://discord.com/terms) s'appliquent aussi.",
    ),
    S_COMMENCE: (
        "✅ C'est parti !",
        "Clique sur le bouton pour entrer. Ça prend une minute :\n\n"
        "**1.** Ton prénom ou pseudo, et quelques mots sur toi\n"
        "**2.** Des questions rapides : tu sais coder ? tu fais des bots ? quels langages ?\n"
        "**3.** Tu reçois tes rôles et le serveur s'ouvre\n\n"
        "En cliquant, tu acceptes [" + S_REGLEMENT + "].",
    ),
    S_ROLES: (
        "🎭 Change tes rôles",
        "Tu as appris un langage ? Tu veux recevoir d'autres notifications ?\n"
        "Clique sur le bouton pour refaire les questions. "
        "Si tu passes une question, tes rôles actuels sont gardés.",
    ),
    S_PUBLIER: (
        "📤 Publie ton bot",
        "Clique sur le bouton et remplis le formulaire.\n\n"
        "**Ce qu'il te faut**\n"
        "• Le nom de ton bot et ce qu'il fait\n"
        "• Son lien d'invitation\n"
        "• Le lien du code (GitHub...) si tu veux le partager\n\n"
        "Un modérateur vérifie, puis ton bot apparaît dans [" + S_BOTS_COMMU + "] avec un fil pour les avis. "
        "Tu gagnes aussi le rôle **" + NOM_ROLE["createur"] + "**.\n\n"
        "⚠️ Ne mets jamais ton token dans le formulaire.",
    ),
    S_FAQ: (
        "❓ Questions fréquentes",
        "**Comment publier mon bot ?**\nVa dans [" + S_PUBLIER + "].\n\n"
        "**Mon bot ne marche pas, qui peut m'aider ?**\nDemande dans [" + S_AIDE_BOTS + "] avec ton code "
        "et le message d'erreur, sans ton token.\n\n"
        "**J'ai montré mon token par erreur !**\nVa tout de suite sur le portail développeur Discord, "
        "onglet Bot, et clique sur « Reset Token ».\n\n"
        "**Comment changer mes rôles ?**\nDans [" + S_ROLES + "].\n\n"
        "**Comment parler au staff ?**\nOuvre un ticket dans [" + S_TICKET + "].",
    ),
    S_TICKET: (
        "🎫 Besoin d'aide ?",
        "Clique sur le bouton ci-dessous pour ouvrir un ticket.\n"
        "Un salon privé sera créé rien que pour toi et le staff.",
    ),
    S_LABO_INFOS: (
        "🔬 Bienvenue dans le labo",
        "Zone réservée aux **modérateurs et fondateurs** pour échanger bots, API, sites et cyber.\n\n"
        "• Dis toujours **d'où vient** un fichier et **ce qu'il fait**\n"
        "• **Retire tes tokens et mots de passe** avant d'envoyer un code\n"
        "• Lis le code avant de le lancer, et teste les outils inconnus dans une **machine virtuelle**\n"
        "• Cyber : seulement sur **tes propres machines**, des CTF, ou avec un accord écrit\n"
        "• Interdit : virus, vol de comptes ou de tokens, bases de données volées",
    ),
}


def permissions_pour(type_perm: str) -> discord.Permissions:
    if type_perm == "admin":
        return discord.Permissions(administrator=True)
    if type_perm == "mod":
        return discord.Permissions(
            kick_members=True, ban_members=True, manage_messages=True,
            moderate_members=True, manage_nicknames=True, mute_members=True,
            deafen_members=True, move_members=True, view_audit_log=True,
        )
    if type_perm == "staff":
        return discord.Permissions(
            manage_messages=True, moderate_members=True, mute_members=True, move_members=True,
        )
    return discord.Permissions.none()


# ============================================================
#  PETITS OUTILS
# ============================================================
def normal(nom: str) -> str:
    """Compare les noms sans être gêné par les majuscules ou les variantes d'emojis."""
    return nom.replace("\ufe0f", "").lower()


def trouver_salon(guild: discord.Guild, nom: str):
    return discord.utils.find(lambda s: normal(s.name) == normal(nom), guild.text_channels)


def trouver_role(guild: discord.Guild, nom: str):
    return discord.utils.find(lambda r: normal(r.name) == normal(nom), guild.roles)


def a_un_role(membre: discord.Member, cles: list) -> bool:
    noms = {normal(NOM_ROLE[cle]) for cle in cles}
    return any(normal(r.name) in noms for r in membre.roles)


def lien_valide(lien: str) -> bool:
    return lien.startswith(("https://", "http://")) and " " not in lien and "\n" not in lien


async def journal(guild: discord.Guild, texte: str, salon: str = S_LOGS):
    """Écrit une ligne dans un salon de logs. N'empêche jamais la commande de marcher."""
    cible = trouver_salon(guild, salon)
    if cible is None:
        return
    try:
        embed = discord.Embed(description=texte[:4000], colour=COULEUR, timestamp=discord.utils.utcnow())
        await cible.send(embed=embed)
    except discord.HTTPException:
        pass


async def repondre(interaction: discord.Interaction, texte: str):
    if interaction.response.is_done():
        await interaction.followup.send(texte, ephemeral=True)
    else:
        await interaction.response.send_message(texte, ephemeral=True)


async def signaler_erreur(interaction: discord.Interaction, erreur: Exception):
    erreur = getattr(erreur, "original", erreur)
    if isinstance(erreur, app_commands.MissingPermissions):
        texte = "Tu n'as pas la permission pour cette commande."
    elif isinstance(erreur, discord.Forbidden):
        texte = "Je n'ai pas les droits (mon rôle doit être tout en haut dans Paramètres → Rôles)."
    else:
        texte = "Une erreur est survenue, regarde la fenêtre du bot."
        print("Erreur :", repr(erreur))
    try:
        await repondre(interaction, texte)
    except discord.HTTPException:
        pass


class Vue(discord.ui.View):
    """Boutons et menus qui préviennent l'utilisateur en cas d'erreur."""
    async def on_error(self, interaction, error, item):
        await signaler_erreur(interaction, error)


class Fenetre(discord.ui.Modal):
    async def on_error(self, interaction, error):
        await signaler_erreur(interaction, error)


# ============================================================
#  ARRIVÉE : présentation + questions qui donnent des rôles
# ============================================================
class QuestionView(Vue):
    """Affiche une question à la fois. 'presentation' vaut None si on change juste ses rôles."""

    def __init__(self, presentation=None, index: int = 0, reponses=None):
        super().__init__(timeout=600)
        self.presentation = presentation
        self.index = index
        self.reponses = reponses if reponses is not None else {}

        question = QUESTIONS[index]
        self.menu = discord.ui.Select(
            placeholder="Choisis une ou plusieurs réponses" if question["multi"] else "Choisis ta réponse",
            min_values=1,
            max_values=len(question["choix"]) if question["multi"] else 1,
            options=[
                discord.SelectOption(label=texte, value=str(i), emoji=emoji)
                for i, (emoji, texte, _role, _couleur) in enumerate(question["choix"])
            ],
        )
        self.menu.callback = self.repondu
        self.add_item(self.menu)

        passer = discord.ui.Button(label="Passer", emoji="⏭️", style=discord.ButtonStyle.secondary)
        passer.callback = self.suite
        self.add_item(passer)

    def embed(self) -> discord.Embed:
        question = QUESTIONS[self.index]
        total = len(QUESTIONS)
        e = discord.Embed(
            title=question["titre"],
            description="Tu peux choisir plusieurs réponses." if question["multi"] else "Une seule réponse.",
            colour=COULEUR,
        )
        e.set_footer(text=f"Question {self.index + 1}/{total}  " + "🟦" * (self.index + 1)
                          + "⬜" * (total - self.index - 1))
        return e

    async def repondu(self, interaction: discord.Interaction):
        self.reponses[self.index] = [int(v) for v in self.menu.values]
        await self.suite(interaction)

    async def suite(self, interaction: discord.Interaction):
        self.stop()
        if self.index + 1 < len(QUESTIONS):
            vue = QuestionView(self.presentation, self.index + 1, self.reponses)
            await interaction.response.edit_message(embed=vue.embed(), view=vue)
        else:
            await terminer_questions(interaction, self.presentation, self.reponses)


def nouveaux_roles(membre: discord.Member, reponses: dict, entree: bool):
    """Calcule les rôles du membre après ses réponses.
    Une question passée ne change rien. Renvoie (tous ses rôles, rôles choisis)."""
    guild = membre.guild
    a_retirer, choisis = set(), []
    for index, choix_faits in reponses.items():
        for i, (_emoji, _texte, nom, _couleur) in enumerate(QUESTIONS[index]["choix"]):
            role = trouver_role(guild, nom)
            if role is None:
                continue
            if i in choix_faits:
                choisis.append(role)
            else:
                a_retirer.add(role)
    finaux = [r for r in membre.roles if not r.is_default() and r not in a_retirer]
    ajouts = list(choisis)
    if entree:
        role_membre = trouver_role(guild, NOM_ROLE["membre"])
        if role_membre is not None:
            ajouts.append(role_membre)
    for role in ajouts:
        if role not in finaux:
            finaux.append(role)
    return finaux, choisis


async def terminer_questions(interaction: discord.Interaction, presentation, reponses: dict):
    membre, guild = interaction.user, interaction.guild
    await interaction.response.defer()
    finaux, choisis = nouveaux_roles(membre, reponses, entree=presentation is not None)
    await membre.edit(roles=finaux, reason="Réponses aux questions")

    liste = " ".join(r.mention for r in choisis) or "Aucun nouveau rôle"
    if presentation is None:
        fin = discord.Embed(title="✅ Tes rôles sont à jour", description=liste, colour=0x2ECC71)
        await interaction.edit_original_response(embed=fin, view=None)
        return

    # Présentation publique + message d'arrivée.
    carte = discord.Embed(title=f"🙋 {presentation['nom']}", description=presentation["bio"], colour=COULEUR)
    carte.set_author(name=str(membre), icon_url=membre.display_avatar.url)
    carte.set_thumbnail(url=membre.display_avatar.url)
    if presentation["projet"]:
        carte.add_field(name="🚧 Ses projets", value=presentation["projet"], inline=False)
    if choisis:
        carte.add_field(name="🎭 Ses rôles", value=liste[:1024], inline=False)
    salon_pres = trouver_salon(guild, S_PRESENTATIONS)
    salon_arr = trouver_salon(guild, S_ARRIVEES)
    try:
        if salon_pres is not None:
            await salon_pres.send(content=membre.mention, embed=carte)
        if salon_arr is not None:
            await salon_arr.send(f"🛬 {membre.mention} vient de rejoindre l'aventure. Bienvenue !")
    except discord.HTTPException as erreur:
        print("Présentation non postée :", erreur)

    etapes = []
    for nom, texte in ((S_GENERAL, "pour dire bonjour"), (S_BOTS_COMMU, "pour découvrir les bots"),
                       (S_PUBLIER, "pour montrer le tien")):
        salon = trouver_salon(guild, nom)
        if salon is not None:
            etapes.append(f"• {salon.mention} {texte}")
    fin = discord.Embed(
        title=f"🎉 Bienvenue {presentation['nom']} !",
        description=f"Le serveur est ouvert.\n\n**Tes rôles :** {liste}\n\n" + "\n".join(etapes),
        colour=0x2ECC71,
    )
    await interaction.edit_original_response(embed=fin, view=None)


class PresentationModal(Fenetre, title="Présente-toi"):
    nom = discord.ui.TextInput(label="Ton prénom ou pseudo", max_length=40)
    bio = discord.ui.TextInput(
        label="Quelques mots sur toi", style=discord.TextStyle.paragraph,
        placeholder="Ce que tu aimes, ce que tu veux apprendre…", max_length=500,
    )
    projet = discord.ui.TextInput(
        label="Tes bots ou projets (facultatif)", style=discord.TextStyle.paragraph,
        required=False, max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        vue = QuestionView({
            "nom": self.nom.value.strip(), "bio": self.bio.value.strip(), "projet": self.projet.value.strip(),
        })
        await interaction.response.send_message(embed=vue.embed(), view=vue, ephemeral=True)


class CommencerView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="J'accepte le règlement et je commence", emoji="🚀",
                       style=discord.ButtonStyle.success, custom_id="commencer_intro")
    async def commencer(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        if a_un_role(interaction.user, ["membre"]):
            await interaction.response.send_message(
                "Tu es déjà membre. Pour changer tes rôles, va dans le salon des rôles.", ephemeral=True
            )
            return
        await interaction.response.send_modal(PresentationModal())


class ModifierRolesView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Changer mes rôles", emoji="🎭",
                       style=discord.ButtonStyle.primary, custom_id="modifier_roles")
    async def modifier(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        vue = QuestionView()
        await interaction.response.send_message(embed=vue.embed(), view=vue, ephemeral=True)


# ============================================================
#  PUBLICATION DE BOTS
# ============================================================
async def poster_bot(guild: discord.Guild, embed: discord.Embed, nom_salon: str) -> discord.Message:
    """Poste la fiche d'un bot, prévient les intéressés et ouvre un fil pour les avis."""
    salon = trouver_salon(guild, nom_salon)
    if salon is None:
        raise RuntimeError(f"Salon introuvable : {nom_salon} (relance /setup)")
    notif = trouver_role(guild, ROLE_NOTIF_BOTS)
    message = await salon.send(
        content=notif.mention if notif else None, embed=embed,
        allowed_mentions=discord.AllowedMentions(roles=True),
    )
    try:
        await message.add_reaction("⭐")
        await message.create_thread(name=f"💬 Avis sur {embed.title}"[:100])
    except discord.HTTPException:
        pass
    return message


class PublierModal(Fenetre, title="Publier mon bot"):
    nom = discord.ui.TextInput(label="Nom du bot", max_length=60)
    description = discord.ui.TextInput(
        label="Que fait ton bot ?", style=discord.TextStyle.paragraph,
        placeholder="Ses commandes principales, ce qui le rend utile…", max_length=1500,
    )
    langage = discord.ui.TextInput(label="Langage (facultatif)", placeholder="Python, JavaScript…",
                                   required=False, max_length=50)
    invitation = discord.ui.TextInput(label="Lien d'invitation (facultatif)", required=False, max_length=400,
                                      placeholder="https://discord.com/oauth2/authorize?...")
    code = discord.ui.TextInput(label="Lien du code (facultatif)", required=False, max_length=400,
                                placeholder="https://github.com/...")

    async def on_submit(self, interaction: discord.Interaction):
        guild, auteur = interaction.guild, interaction.user
        invitation, code = self.invitation.value.strip(), self.code.value.strip()
        if not invitation and not code:
            await interaction.response.send_message(
                "Mets au moins un lien : l'invitation du bot ou son code.", ephemeral=True)
            return
        if any(lien and not lien_valide(lien) for lien in (invitation, code)):
            await interaction.response.send_message(
                "Un lien n'est pas valide : il doit commencer par https://", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)
        embed = discord.Embed(title=self.nom.value.strip(), description=self.description.value.strip(),
                              colour=COULEUR)
        embed.add_field(name="👤 Créateur", value=auteur.mention)
        if self.langage.value.strip():
            embed.add_field(name="⌨️ Langage", value=self.langage.value.strip())
        # L'adresse est affichée en entier pour que chacun voie où elle mène.
        if invitation:
            embed.add_field(name="➕ Inviter le bot", value=invitation, inline=False)
        if code:
            embed.add_field(name="📦 Code", value=code, inline=False)
        embed.set_thumbnail(url=auteur.display_avatar.url)
        embed.set_footer(text=f"ID créateur : {auteur.id}")

        if auteur.id == guild.owner_id or a_un_role(auteur, CLES_FONDATEUR):
            message = await poster_bot(guild, embed, S_MES_BOTS)
            await interaction.followup.send(f"✅ Ton bot est publié : {message.jump_url}", ephemeral=True)
            return

        salon = trouver_salon(guild, S_VALIDATIONS)
        if salon is None:
            await interaction.followup.send("Le salon de validation n'existe pas, préviens le staff.", ephemeral=True)
            return
        await salon.send(content="📥 **Nouveau bot à vérifier**", embed=embed, view=ValidationView())
        await interaction.followup.send(
            "✅ Ton bot est envoyé à la modération. Tu recevras la réponse en message privé.", ephemeral=True)


class PublierView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Publier mon bot", emoji="📤",
                       style=discord.ButtonStyle.success, custom_id="publier_bot")
    async def publier(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        await interaction.response.send_modal(PublierModal())


def id_createur(embed: discord.Embed) -> int:
    return int(embed.footer.text.rsplit(" ", 1)[-1])


async def ecrire_en_prive(guild: discord.Guild, id_membre: int, texte: str):
    try:
        membre = await guild.fetch_member(id_membre)
        await membre.send(texte)
    except discord.HTTPException:
        pass  # Parti du serveur ou messages privés fermés.


# Évite que deux modérateurs traitent la même demande en même temps.
demandes_traitees = set()


class RefusModal(Fenetre, title="Refuser ce bot"):
    raison = discord.ui.TextInput(label="Pourquoi ?", style=discord.TextStyle.paragraph, max_length=500)

    async def on_submit(self, interaction: discord.Interaction):
        message = interaction.message
        if message.id in demandes_traitees:
            await interaction.response.send_message("Cette demande est déjà traitée.", ephemeral=True)
            return
        demandes_traitees.add(message.id)
        embed = message.embeds[0]
        await interaction.response.edit_message(
            content=f"❌ **Refusé** par {interaction.user.mention} : {self.raison.value}", view=None)
        await ecrire_en_prive(
            interaction.guild, id_createur(embed),
            f"❌ Ton bot **{embed.title}** n'a pas été accepté sur **{interaction.guild.name}**.\n"
            f"Raison : {self.raison.value}\nCorrige et propose-le à nouveau quand tu veux.")
        await journal(interaction.guild, f"❌ {interaction.user.mention} a refusé le bot **{embed.title}**")


class ValidationView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id == interaction.guild.owner_id or a_un_role(interaction.user, CLES_MOD):
            return True
        await interaction.response.send_message("Réservé à la modération.", ephemeral=True)
        return False

    @discord.ui.button(label="Accepter", emoji="✅", style=discord.ButtonStyle.success, custom_id="bot_accepter")
    async def accepter(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        demande, guild = interaction.message, interaction.guild
        if demande.id in demandes_traitees:
            await interaction.response.send_message("Cette demande est déjà traitée.", ephemeral=True)
            return
        demandes_traitees.add(demande.id)
        embed = demande.embeds[0]
        try:
            await interaction.response.defer()
            publie = await poster_bot(guild, embed, S_BOTS_COMMU)
        except Exception:
            demandes_traitees.discard(demande.id)  # On pourra réessayer.
            raise
        await interaction.edit_original_response(
            content=f"✅ **Accepté** par {interaction.user.mention} : {publie.jump_url}", view=None)

        role = trouver_role(guild, NOM_ROLE["createur"])
        if role is not None:
            try:
                membre = await guild.fetch_member(id_createur(embed))
                await membre.add_roles(role, reason="Bot publié")
            except discord.HTTPException:
                pass
        await ecrire_en_prive(guild, id_createur(embed),
                              f"✅ Ton bot **{embed.title}** est publié sur **{guild.name}** : {publie.jump_url}")
        await journal(guild, f"✅ {interaction.user.mention} a accepté le bot **{embed.title}**")

    @discord.ui.button(label="Refuser", emoji="❌", style=discord.ButtonStyle.danger, custom_id="bot_refuser")
    async def refuser(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        await interaction.response.send_modal(RefusModal())


# ============================================================
#  TICKETS (boutons persistants + fenêtre de raison)
# ============================================================
def overwrites_ticket(guild: discord.Guild, membre) -> dict:
    """Salon visible seulement par l'ouvreur et le staff."""
    ow = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        membre: discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True),
    }
    acces = {normal(NOM_ROLE[cle]) for cle in CLES_STAFF}
    for role in guild.roles:
        if normal(role.name) in acces:
            ow[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    return ow


async def creer_ticket(interaction: discord.Interaction, raison: str):
    guild, membre = interaction.guild, interaction.user
    await interaction.response.defer(ephemeral=True)

    # Un seul ticket ouvert par personne (repéré par son identifiant dans le sujet du salon).
    marque = f"[{membre.id}]"
    deja = discord.utils.find(
        lambda s: s.name.startswith("ticket-") and marque in (s.topic or ""), guild.text_channels)
    if deja is not None:
        await interaction.followup.send(f"Tu as déjà un ticket ouvert : {deja.mention}", ephemeral=True)
        return

    categorie = discord.utils.get(guild.categories, name=CAT_TICKETS)
    if categorie is None:
        categorie = await guild.create_category(
            CAT_TICKETS,
            overwrites={guild.default_role: discord.PermissionOverwrite(view_channel=False)},
        )

    salon = await categorie.create_text_channel(
        f"ticket-{membre.name}",
        overwrites=overwrites_ticket(guild, membre),
        topic=f"Ticket de {membre} {marque} — {raison}",
    )
    embed = discord.Embed(
        title="🎫 Nouveau ticket",
        description=f"Ouvert par {membre.mention}\n\n**Raison :**\n{raison}",
        colour=COULEUR,
    )
    await salon.send(content=membre.mention, embed=embed, view=FermerTicketView())
    await interaction.followup.send(f"✅ Ton ticket a été créé : {salon.mention}", ephemeral=True)
    await journal(guild, f"🎫 {membre.mention} a ouvert un ticket : {salon.mention}")


class RaisonTicketModal(Fenetre, title="Ouvrir un ticket"):
    raison = discord.ui.TextInput(
        label="Quelle est la raison de ton ticket ?",
        style=discord.TextStyle.paragraph,
        placeholder="Explique ton problème ou ta demande…",
        required=True,
        max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        await creer_ticket(interaction, self.raison.value)


class OuvrirTicketView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un ticket", emoji="🎫",
                       style=discord.ButtonStyle.primary, custom_id="ouvrir_ticket")
    async def ouvrir(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        await interaction.response.send_modal(RaisonTicketModal())


class FermerTicketView(Vue):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Fermer le ticket", emoji="🔒",
                       style=discord.ButtonStyle.danger, custom_id="fermer_ticket")
    async def fermer(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        await interaction.response.send_message("🔒 Fermeture du ticket dans 5 secondes…")
        await asyncio.sleep(5)
        nom = interaction.channel.name
        try:
            await interaction.channel.delete(reason="Ticket fermé")
        except discord.NotFound:
            return  # Déjà fermé par quelqu'un d'autre.
        await journal(interaction.guild, f"🔒 {interaction.user.mention} a fermé **{nom}**")


# Bouton posté sous le texte de chaque salon.
PANNEAUX = {
    S_COMMENCE: CommencerView,
    S_ROLES: ModifierRolesView,
    S_PUBLIER: PublierView,
    S_TICKET: OuvrirTicketView,
}
VUES_PERSISTANTES = [*PANNEAUX.values(), FermerTicketView, ValidationView]


# ============================================================
#  CONSTRUCTION
# ============================================================
def tous_les_roles() -> list:
    """Les rôles de base + un rôle par réponse aux questions."""
    liste = list(ROLES)
    for q in QUESTIONS:
        for _emoji, _texte, nom, couleur in q["choix"]:
            liste.append((nom, nom, couleur, False, "normal"))
    return liste


def probleme_avant_setup(guild: discord.Guild):
    """Vérifie que tout ira bien AVANT de supprimer quoi que ce soit."""
    moi = guild.me
    if not moi.guild_permissions.administrator:
        return "Il me manque la permission « Administrateur »."
    noms = {normal(nom) for (_cle, nom, *_reste) in tous_les_roles()}
    trop_hauts = [r.name for r in guild.roles if normal(r.name) in noms and r >= moi.top_role]
    if trop_hauts:
        return ("Mon rôle est trop bas. Glisse-le tout en haut dans Paramètres → Rôles, "
                "au-dessus de : " + ", ".join(trop_hauts[:10]))
    return None


async def vider(guild: discord.Guild) -> int:
    restants = 0
    for salon in list(guild.channels):
        try:
            await salon.delete(reason="Réinitialisation via /setup")
        except discord.NotFound:
            pass
        except discord.HTTPException:
            restants += 1
    return restants


async def preparer_roles(guild: discord.Guild) -> dict:
    """Crée les rôles manquants et réutilise ceux qui existent (pas de doublons)."""
    roles = {}
    for cle, nom, couleur, hoist, type_perm in tous_les_roles():
        reglages = dict(
            name=nom, colour=discord.Colour(couleur), permissions=permissions_pour(type_perm),
            hoist=hoist, mentionable=False, reason="Construction via /setup",
        )
        existants = [r for r in guild.roles if normal(r.name) == normal(nom) and not r.managed]
        if existants:
            role = max(existants)
            await role.edit(**reglages)
        else:
            role = await guild.create_role(**reglages)
        roles[cle] = role

    # Remet les rôles dans le bon ordre, sous celui du bot. Si Discord refuse, ce n'est pas bloquant.
    try:
        actuels = {r.id: r for r in await guild.fetch_roles()}
        plafond = max(actuels[r.id] for r in guild.me.roles if r.id in actuels)
        les_notres = {r.id for r in roles.values()}
        autres = sorted(r for r in actuels.values()
                        if r.id not in les_notres and not r.is_default() and r < plafond)
        nos_roles = [actuels[r.id] for r in reversed(list(roles.values())) if r.id in actuels]
        # Les rôles des autres bots (gérés par Discord) restent au-dessus pour qu'ils gardent leurs pouvoirs.
        ordre = [r for r in autres if not r.managed] + nos_roles + [r for r in autres if r.managed]
        await guild.edit_role_positions({role: i for i, role in enumerate(ordre, start=1)},
                                        reason="Ordre des rôles via /setup")
    except (discord.HTTPException, ValueError):
        print("  Ordre des rôles non modifié : glisse le rôle du bot tout en haut si besoin.")
    return roles


def droits_categorie(guild: discord.Guild, acces, roles: dict) -> dict:
    if acces == "membres":
        acces = ["membre"] + CLES_STAFF if ACCES_APRES_INTRO else "tous"
    if acces == "tous":
        return {}
    ow = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
    for cle in acces:
        ow[roles[cle]] = discord.PermissionOverwrite(view_channel=True)
    return ow


def droits_lecture_seule(guild: discord.Guild, ow_categorie: dict, ecrit: list, roles: dict) -> dict:
    """Garde la visibilité de la catégorie, mais seuls les rôles 'ecrit' peuvent parler."""
    bloque = dict(send_messages=False, create_public_threads=False, create_private_threads=False)
    libre = dict(send_messages=True, create_public_threads=True)
    ow = {}
    for cible, droits in ow_categorie.items():
        ow[cible] = discord.PermissionOverwrite(view_channel=droits.view_channel)
    ow.setdefault(guild.default_role, discord.PermissionOverwrite()).update(**bloque)
    for cle in ecrit:
        ow.setdefault(roles[cle], discord.PermissionOverwrite()).update(**libre)
    return ow


def remplir_texte(texte: str, guild: discord.Guild, salons: dict) -> str:
    texte = texte.replace("{serveur}", guild.name)
    for nom, salon in salons.items():
        texte = texte.replace(f"[{nom}]", salon.mention)
    return texte


async def construire(guild: discord.Guild, proprietaire: discord.Member) -> dict:
    bilan = {"roles": 0, "categories": 0, "textuels": 0, "vocaux": 0, "alertes": []}

    # 1. Rôles.
    roles = await preparer_roles(guild)
    bilan["roles"] = len(roles)
    for personne, cles in ((proprietaire, ["fondateur", "membre"]), (guild.me, ["bots"])):
        try:
            await personne.add_roles(*[roles[c] for c in cles], reason="Construction via /setup")
        except discord.HTTPException:
            bilan["alertes"].append(f"Donne toi-même le rôle {roles[cles[0]].name} à {personne.mention}.")

    # 2. Catégories + salons.
    salons, vocaux = {}, {}
    for cat in CATEGORIES:
        ow_cat = droits_categorie(guild, cat["acces"], roles)
        categorie = await guild.create_category(cat["nom"], overwrites=ow_cat)
        bilan["categories"] += 1

        for txt in cat["textuels"]:
            options = {}
            if txt["sujet"]:
                options["topic"] = txt["sujet"]
            if txt["ro"]:
                options["overwrites"] = droits_lecture_seule(guild, ow_cat, txt["ecrit"], roles)
            salons[txt["nom"]] = await categorie.create_text_channel(txt["nom"], **options)
            bilan["textuels"] += 1

        for voc in cat["vocaux"]:
            vocaux[voc["nom"]] = await categorie.create_voice_channel(voc["nom"], user_limit=voc["limite"])
            bilan["vocaux"] += 1

    # 3. Textes d'accueil et boutons.
    for nom, (titre, texte) in TEXTES.items():
        embed = discord.Embed(
            title=remplir_texte(titre, guild, {}), description=remplir_texte(texte, guild, salons), colour=COULEUR)
        if nom == S_BIENVENUE and guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        if nom in PANNEAUX:
            await salons[nom].send(embed=embed, view=PANNEAUX[nom]())
        else:
            await salons[nom].send(embed=embed)

    # 4. Réglages du serveur (sans bloquer si l'un échoue).
    try:
        await guild.edit(
            afk_channel=vocaux[V_AFK],
            afk_timeout=300,
            system_channel=salons[S_ARRIVEES],
            verification_level=discord.VerificationLevel.medium,
            explicit_content_filter=discord.ContentFilter.all_members,
            default_notifications=discord.NotificationLevel.only_mentions,
            reason="Réglages via /setup",
        )
        # Les membres ne peuvent pas faire @everyone.
        droits = guild.default_role.permissions
        droits.update(mention_everyone=False)
        await guild.default_role.edit(permissions=droits, reason="Réglages via /setup")
    except discord.HTTPException as erreur:
        bilan["alertes"].append(f"Certains réglages du serveur n'ont pas pu être changés ({erreur}).")

    bilan["salon_bilan"] = salons[S_FONDATEURS]
    return bilan


# ============================================================
#  BOT
# ============================================================
class MonBot(discord.Client):
    def __init__(self):
        super().__init__(
            intents=discord.Intents.default(),
            # Un texte écrit par un membre ne peut pas faire sonner tout le serveur via le bot.
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=True),
        )
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # Rend les boutons fonctionnels même après un redémarrage.
        for vue in VUES_PERSISTANTES:
            self.add_view(vue())

    async def installer_commandes(self, guild: discord.Guild):
        self.tree.copy_global_to(guild=guild)
        try:
            await self.tree.sync(guild=guild)
            print(f"  Commandes prêtes sur : {guild.name}")
        except discord.HTTPException as erreur:
            print(f"  Problème d'installation sur {guild.name} : {erreur}")

    async def on_ready(self):
        print(f"\nConnecté en tant que {self.user}")
        lien = discord.utils.oauth_url(
            self.application_id,
            permissions=discord.Permissions(administrator=True),
            scopes=("bot", "applications.commands"),
        )
        print("\nLien pour ajouter le bot à TON serveur :")
        print(lien, "\n")
        for guild in self.guilds:
            await self.installer_commandes(guild)
        print("Laisse cette fenêtre ouverte. Ctrl+C pour arrêter.\n")

    async def on_guild_join(self, guild: discord.Guild):
        await self.installer_commandes(guild)


bot = MonBot()


# ---------- /setup avec confirmation ----------
setups_en_cours = set()


async def lancer_setup(guild: discord.Guild, proprietaire: discord.Member):
    """Vide, reconstruit, puis envoie le bilan.
    Le salon où /setup a été tapé n'existe plus : le bilan part dans un nouveau salon."""
    print(f"Construction de {guild.name} en cours…")
    try:
        restants = await vider(guild)
        bilan = await construire(guild, proprietaire)
    except Exception as erreur:
        print("Erreur pendant /setup :", repr(erreur))
        try:
            await proprietaire.send(
                f"❌ La construction de **{guild.name}** s'est arrêtée : {erreur}\n"
                "Vérifie que mon rôle est tout en haut, crée un salon, puis relance /setup.")
        except discord.HTTPException:
            pass
        return

    texte = (
        f"✅ {proprietaire.mention} Serveur construit : {bilan['roles']} rôles, {bilan['categories']} catégories, "
        f"{bilan['textuels']} salons écrits, {bilan['vocaux']} salons vocaux.\n\n"
        "**À faire maintenant**\n"
        "• Donne le rôle **" + NOM_ROLE["mod"] + "** à tes modérateurs : ils verront le labo privé\n"
        "• Publie ton premier bot avec le bouton du salon « publier-mon-bot »"
    )
    if ACCES_APRES_INTRO:
        texte += "\n• Les membres déjà présents doivent passer par « commence-ici » pour voir le serveur"
    if restants:
        texte += f"\n• {restants} ancien(s) salon(s) n'ont pas pu être supprimés, retire-les à la main"
    for alerte in bilan["alertes"]:
        texte += f"\n• {alerte}"
    print("Construction terminée.")
    await bilan["salon_bilan"].send(texte[:2000])


class ConfirmSetup(Vue):
    def __init__(self, auteur_id: int):
        super().__init__(timeout=60)
        self.auteur_id = auteur_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.auteur_id:
            await interaction.response.send_message("Ce n'est pas pour toi.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Oui, tout refaire", style=discord.ButtonStyle.danger)
    async def oui(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        guild = interaction.guild
        self.stop()
        if guild.id in setups_en_cours:
            await interaction.response.edit_message(content="Une construction est déjà en cours.", view=None)
            return
        setups_en_cours.add(guild.id)
        try:
            await interaction.response.edit_message(
                content="🔧 Construction en cours, ça prend quelques minutes. Ce salon va disparaître : "
                        "le bilan arrivera dans « salon-fondateurs ».", view=None)
            await lancer_setup(guild, interaction.user)
        finally:
            setups_en_cours.discard(guild.id)

    @discord.ui.button(label="Non, annuler", style=discord.ButtonStyle.secondary)
    async def non(self, interaction: discord.Interaction, bouton: discord.ui.Button):
        self.stop()
        await interaction.response.edit_message(content="Annulé, rien n'a été touché.", view=None)


@bot.tree.command(name="setup", description="Vide puis reconstruit tout le serveur (propriétaire uniquement)")
@app_commands.guild_only()
@app_commands.default_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    if interaction.user.id != interaction.guild.owner_id:
        await interaction.response.send_message("Seul le propriétaire peut lancer /setup.", ephemeral=True)
        return
    probleme = probleme_avant_setup(interaction.guild)
    if probleme:
        await interaction.response.send_message(f"❌ {probleme}\nRien n'a été supprimé.", ephemeral=True)
        return
    await interaction.response.send_message(
        f"⚠️ Cela va **supprimer TOUS les salons** de **{interaction.guild.name}** et leurs messages, "
        "puis reconstruire le serveur entier. C'est **définitif**. Tu confirmes ?",
        view=ConfirmSetup(interaction.user.id), ephemeral=True,
    )


# ---------- Modération ----------
async def peut_sanctionner(interaction: discord.Interaction, membre: discord.Member) -> bool:
    """Empêche un modérateur de sanctionner quelqu'un d'aussi haut ou plus haut que lui."""
    auteur, guild = interaction.user, interaction.guild
    if membre.id == auteur.id:
        texte = "Tu ne peux pas te sanctionner toi-même."
    elif membre.id == guild.owner_id or membre.id == guild.me.id:
        texte = "Impossible de sanctionner cette personne."
    elif auteur.id != guild.owner_id and membre.top_role >= auteur.top_role:
        texte = f"{membre.mention} a un rôle égal ou supérieur au tien."
    elif membre.top_role >= guild.me.top_role:
        texte = "Mon rôle est trop bas : glisse-le tout en haut dans Paramètres → Rôles."
    else:
        return True
    await interaction.response.send_message(texte, ephemeral=True)
    return False


async def confirmer_sanction(interaction: discord.Interaction, texte: str):
    await interaction.response.send_message(texte, ephemeral=True)
    await journal(interaction.guild, f"{texte}\nPar {interaction.user.mention}", S_SANCTIONS)


@bot.tree.command(name="clear", description="Supprime les X derniers messages")
@app_commands.describe(nombre="Combien (1 à 100)")
@app_commands.guild_only()
@app_commands.default_permissions(manage_messages=True)
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, nombre: app_commands.Range[int, 1, 100]):
    await interaction.response.defer(ephemeral=True)
    supprimes = await interaction.channel.purge(limit=nombre)
    await interaction.followup.send(f"🧹 {len(supprimes)} message(s) supprimé(s).", ephemeral=True)


@bot.tree.command(name="kick", description="Expulse un membre")
@app_commands.describe(membre="Le membre", raison="Pourquoi")
@app_commands.guild_only()
@app_commands.default_permissions(kick_members=True)
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, membre: discord.Member,
               raison: app_commands.Range[str, 1, 400] = "Non précisée"):
    if not await peut_sanctionner(interaction, membre):
        return
    await membre.kick(reason=raison)
    await confirmer_sanction(interaction, f"👢 {membre.mention} expulsé. Raison : {raison}")


@bot.tree.command(name="ban", description="Bannit un membre")
@app_commands.describe(membre="Le membre", raison="Pourquoi")
@app_commands.guild_only()
@app_commands.default_permissions(ban_members=True)
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, membre: discord.Member,
              raison: app_commands.Range[str, 1, 400] = "Non précisée"):
    if not await peut_sanctionner(interaction, membre):
        return
    await membre.ban(reason=raison)
    await confirmer_sanction(interaction, f"🔨 {membre.mention} banni. Raison : {raison}")


@bot.tree.command(name="mute", description="Rend muet X minutes")
@app_commands.describe(membre="Le membre", minutes="Durée (min)", raison="Pourquoi")
@app_commands.guild_only()
@app_commands.default_permissions(moderate_members=True)
@app_commands.checks.has_permissions(moderate_members=True)
async def mute(interaction: discord.Interaction, membre: discord.Member,
               minutes: app_commands.Range[int, 1, 40320],
               raison: app_commands.Range[str, 1, 400] = "Non précisée"):
    if not await peut_sanctionner(interaction, membre):
        return
    await membre.timeout(timedelta(minutes=minutes), reason=raison)
    await confirmer_sanction(interaction, f"🔇 {membre.mention} muet {minutes} min. Raison : {raison}")


@bot.tree.command(name="unmute", description="Enlève le mute")
@app_commands.describe(membre="Le membre")
@app_commands.guild_only()
@app_commands.default_permissions(moderate_members=True)
@app_commands.checks.has_permissions(moderate_members=True)
async def unmute(interaction: discord.Interaction, membre: discord.Member):
    if not await peut_sanctionner(interaction, membre):
        return
    await membre.timeout(None, reason="Mute retiré")
    await confirmer_sanction(interaction, f"🔊 {membre.mention} n'est plus muet.")


def niveau_warn(membre: discord.Member) -> int:
    noms = {normal(r.name) for r in membre.roles}
    niveau = 0
    for i, nom in enumerate(NIVEAUX_WARN, start=1):
        if normal(nom) in noms:
            niveau = i
    return niveau


@bot.tree.command(name="warn", description="Donne un avertissement (3 = mute 24h)")
@app_commands.describe(membre="Le membre", raison="Pourquoi")
@app_commands.guild_only()
@app_commands.default_permissions(moderate_members=True)
@app_commands.checks.has_permissions(moderate_members=True)
async def warn(interaction: discord.Interaction, membre: discord.Member,
               raison: app_commands.Range[str, 1, 400] = "Non précisée"):
    if not await peut_sanctionner(interaction, membre):
        return
    actuel = niveau_warn(membre)
    if actuel >= 3:
        await interaction.response.send_message(f"{membre.mention} est déjà au niveau 3.", ephemeral=True)
        return
    nouveau = actuel + 1
    role = trouver_role(interaction.guild, NIVEAUX_WARN[nouveau - 1])
    if role is None:
        await interaction.response.send_message(
            f"Le rôle « {NIVEAUX_WARN[nouveau - 1]} » n'existe pas. Recrée-le ou relance /setup.", ephemeral=True)
        return
    await membre.add_roles(role, reason=f"Warn {nouveau} : {raison}")
    extra = ""
    if nouveau == 3:
        await membre.timeout(timedelta(days=1), reason="3e avertissement")
        extra = " Il est muet 24h."
    await confirmer_sanction(
        interaction, f"⚠️ {membre.mention} reçoit l'avertissement **{nouveau}/3**. Raison : {raison}.{extra}")


@bot.tree.command(name="unwarn", description="Retire le dernier avertissement d'un membre")
@app_commands.describe(membre="Le membre")
@app_commands.guild_only()
@app_commands.default_permissions(moderate_members=True)
@app_commands.checks.has_permissions(moderate_members=True)
async def unwarn(interaction: discord.Interaction, membre: discord.Member):
    if not await peut_sanctionner(interaction, membre):
        return
    actuel = niveau_warn(membre)
    if actuel == 0:
        await interaction.response.send_message(f"{membre.mention} n'a aucun avertissement.", ephemeral=True)
        return
    role = trouver_role(interaction.guild, NIVEAUX_WARN[actuel - 1])
    if role is not None:
        await membre.remove_roles(role, reason="Avertissement retiré")
    await confirmer_sanction(interaction, f"✅ {membre.mention} repasse au niveau {actuel - 1}/3.")


@bot.tree.command(name="annonce", description="Envoie une annonce dans un salon")
@app_commands.describe(salon="Le salon", message="Le texte", notifier="Prévenir ceux qui ont le rôle Notif Annonces")
@app_commands.guild_only()
@app_commands.default_permissions(manage_guild=True)
@app_commands.checks.has_permissions(manage_guild=True)
async def annonce(interaction: discord.Interaction, salon: discord.TextChannel,
                  message: app_commands.Range[str, 1, 1800], notifier: bool = False):
    role = trouver_role(interaction.guild, ROLE_NOTIF_ANNONCES) if notifier else None
    entete = f"{role.mention}\n" if role else ""
    await salon.send(
        f"{entete}📢 **Annonce**\n\n{message}",
        allowed_mentions=discord.AllowedMentions(
            everyone=interaction.permissions.mention_everyone, roles=True, users=True),
    )
    await interaction.response.send_message(f"Annonce envoyée dans {salon.mention}.", ephemeral=True)


@bot.tree.error
async def sur_erreur(interaction: discord.Interaction, erreur: app_commands.AppCommandError):
    await signaler_erreur(interaction, erreur)


def lire_token() -> str:
    """Demande le token à chaque lancement. Rien n'est lu ni enregistré sur le disque."""
    print("Colle le token de ton bot, puis appuie sur Entrée.")
    while True:
        token = input("Token : ").strip()
        if token:
            return token
        print("Aucun token donné, réessaie.")


if __name__ == "__main__":
    try:
        bot.run(lire_token())
    except discord.LoginFailure:
        sys.exit("Token incorrect. Relance le bot et colle le bon token.")
