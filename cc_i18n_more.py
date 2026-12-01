# -*- coding: utf-8 -*-
"""cc_i18n_more.py - German, French and Polish UI strings.
Same ids and {n} placeholders as the Russian/English table in cc_i18n.py.
A missing id falls back to English, so a new string never shows up as a bare id."""

DE = {
    'app_title': 'Doom BFA Untertitel-Editor',
    'ok': 'OK',
    'cancel': 'Abbrechen',
    'close': 'Schließen',
    'browse': 'Durchsuchen…',
    'create': 'Erstellen',
    'toolbar': 'Werkzeugleiste',
    'levels': 'Level (.ccscript-Dateien)',
    'other_keys': 'Sonstige Schlüssel',
    'welcome': 'Erstellen Sie ein neues Untertitelprojekt auf Basis der englischen Untertitel\noder öffnen Sie ein vorhandenes Projekt.',
    'progress': 'Übersetzte Schlüssel: {0} / {1}  ({2:.1f}%)',

    'menu_file': '&Datei',
    'menu_edit': '&Bearbeiten',
    'menu_view': '&Ansicht',
    'menu_tools': '&Extras',
    'menu_help': '&Hilfe',
    'act_new': 'Neues Projekt…',
    'act_open': 'Projekt öffnen…',
    'act_recent': 'Zuletzt geöffnet',
    'recent_none': '(leer)',
    'act_save': 'Speichern',
    'act_quit': 'Beenden',
    'act_undo': 'Rückgängig',
    'act_redo': 'Wiederholen',
    'act_ins_same': '+ Abschnitt (gleicher Name)',
    'act_ins_new': '+ Abschnitt (neuer Name)',
    'act_delete': 'Abschnitt löschen',
    'act_color': 'Farbe ändern…',
    'act_next_empty': 'Nächste unübersetzte',
    'act_next_long': 'Nächste zu lange',
    'act_find': 'Suchen',
    'act_link': 'Identische Abschnitte verknüpfen',
    'act_check': 'Projekt prüfen…',
    'act_settings': 'Einstellungen…',
    'act_help': 'Anleitung',
    'act_about': 'Über',
    'act_copy_key': 'Schlüssel kopieren',
    'view_time_clock': 'Zeit: MM:SS',
    'view_time_ms': 'Zeit: Millisekunden',
    'view_columns': 'Spalten',
    'tip_ins_same': 'Ein weiterer Untertitel desselben Sounds direkt nach dem aktuellen (für lange Sätze). '
                    'Der Schlüssel ist die erste freie Nummer.',
    'tip_ins_new': 'Abschnitt für einen anderen Sound (fragt nach dem Namen). Nur in dieser Datei.',
    'tip_delete': 'Abschnitt samt .lang-Schlüssel löschen (Strg+Z macht es rückgängig)',
    'tip_color_act': 'Textfarbe dieses Untertitels wählen',
    'tip_next_empty': 'Zum nächsten Schlüssel ohne Übersetzung springen (ganzes Projekt)',
    'tip_next_long': 'Zum nächsten Text über dem Limit springen',
    'tip_link_setting': 'Abschnitte mit gleichem Schlüssel und gleicher Zeit (generic.ccscript, Level-Dateien, '
                        'Shader-/Dateipfad-Zwillinge) ändern sich gemeinsam: Zeit, Priorität, Farbe, '
                        'Einfügen und Löschen.',

    'col_num': '#',
    'col_name': 'Sound (name)',
    'col_color': 'Farbe',
    'col_prio': 'Prio.',
    'col_time': 'Zeit',
    'col_etime': 'Engl. Zeit',
    'col_eng': 'Englischer Text',
    'col_text': 'Übersetzung',
    'col_len': 'Länge',
    'col_key': 'Schlüssel',
    'col_link': 'Link',
    'tip_color': 'RGB {0}, {1}, {2}\nDoppelklick zum Ändern',
    'tip_time': 'Millisekunden (75000) oder MM:SS (1:15, 1:15.5)',
    'tip_time_same': 'Noch identisch mit der englischen Version – bitte prüfen',
    'tip_len': 'Zeichen / Limit ({0}). Roter Punkt – der Text passt nicht auf den Bildschirm.',
    'tip_link': 'Derselbe Abschnitt existiert auch in: {0}',
    'detail_eng': 'Englisch:',
    'detail_tr': 'Übersetzung:',
    'count_limit': '{0} / {1} Zeichen',
    'count_plain': '{0} Zeichen',

    'filter_placeholder': 'Suche in Sound, Schlüssel, englischem Text und Übersetzung…',
    'cb_empty': 'nur unübersetzte',
    'cb_long': 'nur zu lange',
    'cb_time': 'Zeit unverändert',
    'cb_time_tip': 'Zeilen, deren Zeit noch der englischen entspricht',

    'ask_save': 'Es gibt ungespeicherte Änderungen. Speichern?',
    'new_title': 'Neues Untertitelprojekt',
    'new_hint': 'Alle .ccscript- und .lang-Dateien werden aus den englischen Untertiteln erstellt.',
    'new_lang': 'Name der Sprache:',
    'new_folder': 'Projektordner:',
    'new_base': 'Englische Basis: {0}',
    'new_err_base': 'Englische Basis (cc/english und strings/english_cc.lang) nicht gefunden. '
                    'Legen Sie sie unter Extras → Einstellungen fest.',
    'new_err_lang': 'Name: lateinische Buchstaben, Ziffern und „_“, beginnend mit einem Buchstaben (z. B. german).',
    'new_err_exists': 'Der Ordner existiert bereits und ist nicht leer:\n{0}',
    'new_will_create': 'Wird erstellt:\n{0}\n{1}',
    'open_title': 'Projekt öffnen',
    'open_choose': 'Projekt auswählen:',
    'err_no_project': 'In diesem Ordner gibt es kein Untertitelprojekt (cc/<Sprache> und strings/<Sprache>_cc.lang):\n{0}',
    'err_open': 'Das Projekt konnte nicht geöffnet werden:\n{0}',
    'err_create': 'Das Projekt konnte nicht erstellt werden:\n{0}',
    'err_save': 'Speichern fehlgeschlagen:\n{0}',
    'err_time': 'Die Zeit „{0}“ konnte nicht gelesen werden.\nErlaubt: Millisekunden (75000) oder MM:SS (1:15, 1:15.5).',
    'err_key_format': 'Ein Schlüssel muss so aussehen: #cc_<Kategorie>_<Nummer>, z. B. #cc_pda_00000000418.',
    'err_key_exists': 'Dieser Schlüssel existiert bereits.',
    'ins_new_title': 'Neuer Abschnitt',
    'ins_new_prompt': 'Soundname (name) für den neuen Abschnitt:',
    'del_title': 'Abschnitt löschen',
    'del_linked': 'Derselbe Abschnitt existiert noch an {0} weiteren Stellen: {1}.\nÜberall löschen oder nur hier?',
    'del_all': 'Überall löschen ({0})',
    'del_one': 'Nur hier',
    'pick_color': 'Untertitelfarbe',
    'recolor_all': 'Die alte Farbe wird noch in {0} weiteren Abschnitten verwendet.\nÜberall durch die neue ersetzen?',
    'status_saved': 'Gespeicherte Dateien: {0}  ({1})',
    'status_created': 'Projekt erstellt: {0}. Zeiten und Übersetzungen eingeben, dann speichern (Strg+S).',
    'status_opened': 'Geöffnet: {0}',
    'status_warnings': 'Projekt mit {0} Hinweisen geöffnet (Extras → Projekt prüfen)',
    'status_inserted': 'Abschnitt hinzugefügt: {0}',
    'status_deleted': 'Gelöschte Abschnitte: {0}  (Strg+Z zum Rückgängigmachen)',
    'status_link_on': 'Identische Abschnitte sind verknüpft',
    'status_link_off': 'Verknüpfung aus: nur der gewählte Abschnitt ändert sich',
    'status_nothing_more_empty': 'Keine unübersetzten Schlüssel mehr',
    'status_nothing_more_long': 'Keine Texte über dem Limit',

    'settings_title': 'Einstellungen',
    'set_limit': 'Max. Länge eines Untertitels (Zeichen):',
    'set_limit_tip': 'Etwa 155 für die englische Schrift des Spiels. Den passenden Wert für Ihre Schrift im Spiel testen.',
    'set_fmt': 'Zeitformat:',
    'fmt_clock': 'MM:SS (1:15)',
    'fmt_ms': 'Millisekunden (75000)',
    'set_link': 'Identische Abschnitte verknüpfen',
    'set_english': 'Ordner der englischen Basis:',
    'set_ui': 'Sprache der Oberfläche:',
    'ui_auto': 'Automatisch',
    'set_restart': 'Die Sprache der Oberfläche wird nach einem Neustart übernommen.',

    'check_title': 'Projektprüfung',
    'check_level': 'Datei',
    'check_message': 'Hinweis',
    'check_hint': 'Doppelklick auf eine Zeile springt zur Stelle.',
    'check_summary': 'Übersetzte Schlüssel: {0} von {1}.  Fehler: {2}, Warnungen: {3}, Hinweise: {4}.',
    'issue_ccscript': '.ccscript-Datei: {0}',
    'issue_missing_key': 'Schlüssel wird in .ccscript verwendet, fehlt aber in der .lang (leer hinzugefügt)',
    'issue_lang_dup': 'Schlüssel kommt mehrfach in der .lang vor (letzter nicht leerer Wert behalten)',
    'issue_lang_bad_line': 'Unlesbare .lang-Zeile: {0}',
    'issue_lang_unterminated': '.lang-Zeile ohne schließendes Anführungszeichen',
    'issue_lang_trailing': 'Überzählige Zeichen nach dem schließenden Anführungszeichen (wird beim Speichern korrigiert)',
    'issue_too_long': 'Text länger als das Limit: {0}',
    'issue_time_backwards': 'Zeit läuft rückwärts: {0}',
    'issue_time_conflict': 'Derselbe Schlüssel hat in verschiedenen Abschnitten unterschiedliche Zeiten: {0} ms. Kann Absicht sein.',

    'help_title': 'Anleitung',
    'about_text': 'Doom BFA Untertitel-Editor\nErstellt Untertitel für andere Sprachen auf Basis der englischen.',
    'help_html': (
        '<h3>Ablauf</h3>'
        '<p>Links stehen die Level (.ccscript-Dateien). <b>12/20</b> = übersetzte Abschnitte des Levels. '
        'Grün: Level fertig, roter Punkt: ein Text ist zu lang.</p>'
        '<p>Geben Sie pro Zeile die <b>Zeit</b> ein, zu der der Satz beginnt (<code>75000</code> oder <code>1:15</code>), '
        'sowie die <b>Übersetzung</b>. Soundname, Farbe und Priorität stammen aus der englischen Version und können geändert werden.</p>'
        '<h3>Tastenkürzel</h3><ul>'
        '<li><b>Tab / Umschalt+Tab</b> – Zeit → Übersetzung → Zeit der nächsten Zeile</li>'
        '<li><b>Enter</b> – bestätigen und eine Zeile tiefer (im unteren Feld: nächster Schlüssel)</li>'
        '<li><b>F2</b> oder Doppelklick – Zelle bearbeiten; Doppelklick auf die Farbzelle wählt eine Farbe</li>'
        '<li><b>F3</b> – nächste unübersetzte, <b>F4</b> – nächste zu lange</li>'
        '<li><b>Strg+Einfg</b> – Abschnitt mit gleichem Namen hinzufügen (zu lange Sätze in zwei teilen)</li>'
        '<li><b>Strg+Umschalt+Einfg</b> – Abschnitt mit neuem Namen; <b>Strg+Umschalt+Entf</b> – Abschnitt löschen</li>'
        '<li><b>Strg+Z / Strg+Y</b> – rückgängig / wiederholen, <b>Strg+S</b> – speichern, <b>Strg+F</b> – suchen</li></ul>'
        '<h3>Verknüpfte Abschnitte</h3>'
        '<p>Dasselbe Audio ist oft mehrfach beschrieben: in generic.ccscript, in einer Level-Datei, '
        'als Shader-Name und als Dateipfad. Solche Abschnitte (<b>gleicher Schlüssel und gleiche Zeit</b>, in der Spalte „Link“ '
        'mit ↔ markiert) ändern sich gemeinsam – Zeit, Priorität, Farbe, Einfügen und Löschen. '
        'Der Text wird über den Schlüssel selbst geteilt. Ausschalten: Extras → Identische Abschnitte verknüpfen.</p>'
        '<h3>Neue Abschnitte und Schlüssel</h3>'
        '<p>Ein neuer Abschnitt erhält einen Schlüssel derselben Kategorie (<code>#cc_pda_…</code>) mit der <b>ersten freien Nummer</b> '
        '(geprüft gegen die .lang und die englische Basis); ein leerer Eintrag wird in der .lang direkt nach dem Schlüssel '
        'des Nachbarn eingefügt. Beim Löschen eines Abschnitts wird sein Schlüssel aus der .lang entfernt, sofern er nirgends mehr benötigt wird.</p>'
        '<h3>Tipps</h3><ul>'
        '<li>Gelbe Zeit = noch identisch mit der englischen (ignorieren, wenn sie wirklich gleich ist).</li>'
        '<li>Zeichenlimit: Extras → Einstellungen. Roter Punkt in der Spalte „Länge“ und in der Levelliste.</li>'
        '<li>„Sonstige Schlüssel“ sind Texte, die in keiner .ccscript vorkommen (Waffen, Gegner, Sounds, Kampfsprüche…).</li>'
        '<li>Extras → Projekt prüfen listet Probleme auf und springt dorthin.</li>'
        '<li>Beim Speichern werden nur geänderte Dateien geschrieben.</li></ul>'),
}

FR = {
    'app_title': 'Éditeur de sous-titres Doom BFA',
    'ok': 'OK',
    'cancel': 'Annuler',
    'close': 'Fermer',
    'browse': 'Parcourir…',
    'create': 'Créer',
    'toolbar': 'Barre d’outils',
    'levels': 'Niveaux (fichiers .ccscript)',
    'other_keys': 'Autres clés',
    'welcome': 'Créez un nouveau projet de sous-titres à partir des sous-titres anglais\nou ouvrez un projet existant.',
    'progress': 'Clés traduites : {0} / {1}  ({2:.1f} %)',

    'menu_file': '&Fichier',
    'menu_edit': '&Édition',
    'menu_view': '&Affichage',
    'menu_tools': '&Outils',
    'menu_help': '&Aide',
    'act_new': 'Nouveau projet…',
    'act_open': 'Ouvrir un projet…',
    'act_recent': 'Projets récents',
    'recent_none': '(vide)',
    'act_save': 'Enregistrer',
    'act_quit': 'Quitter',
    'act_undo': 'Annuler',
    'act_redo': 'Rétablir',
    'act_ins_same': '+ Section (même nom)',
    'act_ins_new': '+ Section (nouveau nom)',
    'act_delete': 'Supprimer la section',
    'act_color': 'Changer la couleur…',
    'act_next_empty': 'Prochaine non traduite',
    'act_next_long': 'Prochaine trop longue',
    'act_find': 'Rechercher',
    'act_link': 'Lier les sections identiques',
    'act_check': 'Vérifier le projet…',
    'act_settings': 'Paramètres…',
    'act_help': 'Mode d’emploi',
    'act_about': 'À propos',
    'act_copy_key': 'Copier la clé',
    'view_time_clock': 'Temps : MM:SS',
    'view_time_ms': 'Temps : millisecondes',
    'view_columns': 'Colonnes',
    'tip_ins_same': 'Un autre sous-titre du même son juste après l’actuel (pour les phrases longues). '
                    'La clé est le premier numéro libre.',
    'tip_ins_new': 'Section pour un autre son (demande un nom). Dans ce fichier uniquement.',
    'tip_delete': 'Supprimer la section et sa clé .lang (Ctrl+Z pour annuler)',
    'tip_color_act': 'Choisir la couleur du texte de ce sous-titre',
    'tip_next_empty': 'Aller à la prochaine clé sans traduction (tout le projet)',
    'tip_next_long': 'Aller au prochain texte dépassant la limite',
    'tip_link_setting': 'Les sections ayant la même clé et le même temps (generic.ccscript, fichiers de niveau, '
                        'doublons shader/chemin de fichier) changent ensemble : temps, priorité, couleur, '
                        'insertion et suppression.',

    'col_num': '#',
    'col_name': 'Son (name)',
    'col_color': 'Couleur',
    'col_prio': 'Prio.',
    'col_time': 'Temps',
    'col_etime': 'Temps angl.',
    'col_eng': 'Texte anglais',
    'col_text': 'Traduction',
    'col_len': 'Longueur',
    'col_key': 'Clé',
    'col_link': 'Lien',
    'tip_color': 'RVB {0}, {1}, {2}\nDouble-clic pour modifier',
    'tip_time': 'Millisecondes (75000) ou MM:SS (1:15, 1:15.5)',
    'tip_time_same': 'Toujours identique à la version anglaise — à vérifier',
    'tip_len': 'Caractères / limite ({0}). Point rouge — le texte ne tiendra pas à l’écran.',
    'tip_link': 'La même section existe aussi dans : {0}',
    'detail_eng': 'Anglais :',
    'detail_tr': 'Traduction :',
    'count_limit': '{0} / {1} car.',
    'count_plain': '{0} car.',

    'filter_placeholder': 'Rechercher dans le son, la clé, le texte anglais et la traduction…',
    'cb_empty': 'non traduites seulement',
    'cb_long': 'trop longues seulement',
    'cb_time': 'temps inchangé',
    'cb_time_tip': 'Lignes dont le temps est encore égal au temps anglais',

    'ask_save': 'Des modifications ne sont pas enregistrées. Les enregistrer ?',
    'new_title': 'Nouveau projet de sous-titres',
    'new_hint': 'Tous les fichiers .ccscript et .lang seront créés à partir des sous-titres anglais.',
    'new_lang': 'Nom de la langue :',
    'new_folder': 'Dossier du projet :',
    'new_base': 'Base anglaise : {0}',
    'new_err_base': 'Base anglaise (cc/english et strings/english_cc.lang) introuvable. '
                    'Indiquez-la dans Outils → Paramètres.',
    'new_err_lang': 'Nom : lettres latines, chiffres et « _ », commençant par une lettre (par ex. german).',
    'new_err_exists': 'Le dossier existe déjà et n’est pas vide :\n{0}',
    'new_will_create': 'Sera créé :\n{0}\n{1}',
    'open_title': 'Ouvrir un projet',
    'open_choose': 'Choisissez un projet :',
    'err_no_project': 'Aucun projet de sous-titres dans ce dossier (cc/<langue> et strings/<langue>_cc.lang) :\n{0}',
    'err_open': 'Impossible d’ouvrir le projet :\n{0}',
    'err_create': 'Impossible de créer le projet :\n{0}',
    'err_save': 'Impossible d’enregistrer :\n{0}',
    'err_time': 'Impossible de lire le temps « {0} ».\nUtilisez des millisecondes (75000) ou MM:SS (1:15, 1:15.5).',
    'err_key_format': 'Une clé doit avoir la forme #cc_<catégorie>_<numéro>, par ex. #cc_pda_00000000418.',
    'err_key_exists': 'Cette clé existe déjà.',
    'ins_new_title': 'Nouvelle section',
    'ins_new_prompt': 'Nom du son (name) pour la nouvelle section :',
    'del_title': 'Supprimer la section',
    'del_linked': 'La même section existe dans {0} autres endroits : {1}.\nSupprimer partout ou seulement ici ?',
    'del_all': 'Supprimer partout ({0})',
    'del_one': 'Seulement ici',
    'pick_color': 'Couleur du sous-titre',
    'recolor_all': 'L’ancienne couleur est encore utilisée dans {0} autres sections.\nLa remplacer partout par la nouvelle ?',
    'status_saved': 'Fichiers enregistrés : {0}  ({1})',
    'status_created': 'Projet créé : {0}. Saisissez les temps et les traductions, puis enregistrez (Ctrl+S).',
    'status_opened': 'Ouvert : {0}',
    'status_warnings': 'Projet ouvert avec {0} remarques (Outils → Vérifier le projet)',
    'status_inserted': 'Section ajoutée : {0}',
    'status_deleted': 'Sections supprimées : {0}  (Ctrl+Z pour annuler)',
    'status_link_on': 'Les sections identiques sont liées',
    'status_link_off': 'Liaison désactivée : seule la section sélectionnée change',
    'status_nothing_more_empty': 'Plus aucune clé non traduite',
    'status_nothing_more_long': 'Aucun texte au-dessus de la limite',

    'settings_title': 'Paramètres',
    'set_limit': 'Longueur max. d’un sous-titre (caractères) :',
    'set_limit_tip': 'Environ 155 pour la police anglaise du jeu. Trouvez la bonne valeur pour votre police en testant dans le jeu.',
    'set_fmt': 'Format du temps :',
    'fmt_clock': 'MM:SS (1:15)',
    'fmt_ms': 'Millisecondes (75000)',
    'set_link': 'Lier les sections identiques',
    'set_english': 'Dossier de la base anglaise :',
    'set_ui': 'Langue de l’interface :',
    'ui_auto': 'Automatique',
    'set_restart': 'La langue de l’interface s’applique après un redémarrage.',

    'check_title': 'Vérification du projet',
    'check_level': 'Fichier',
    'check_message': 'Remarque',
    'check_hint': 'Double-cliquez sur une ligne pour y accéder.',
    'check_summary': 'Clés traduites : {0} sur {1}.  Erreurs : {2}, avertissements : {3}, notes : {4}.',
    'issue_ccscript': 'Fichier .ccscript : {0}',
    'issue_missing_key': 'Clé utilisée dans .ccscript mais absente du .lang (ajoutée vide)',
    'issue_lang_dup': 'Clé présente plusieurs fois dans le .lang (dernière valeur non vide conservée)',
    'issue_lang_bad_line': 'Ligne .lang illisible : {0}',
    'issue_lang_unterminated': 'Ligne .lang sans guillemet fermant',
    'issue_lang_trailing': 'Caractères superflus après le guillemet fermant (corrigé à l’enregistrement)',
    'issue_too_long': 'Texte plus long que la limite : {0}',
    'issue_time_backwards': 'Le temps recule : {0}',
    'issue_time_conflict': 'La même clé a des temps différents dans plusieurs sections : {0} ms. Peut être voulu.',

    'help_title': 'Mode d’emploi',
    'about_text': 'Éditeur de sous-titres Doom BFA\nCrée des sous-titres pour d’autres langues à partir des sous-titres anglais.',
    'help_html': (
        '<h3>Déroulement</h3>'
        '<p>À gauche : les niveaux (fichiers .ccscript). <b>12/20</b> = sections traduites du niveau. '
        'Vert : niveau terminé, point rouge : un texte est trop long.</p>'
        '<p>Pour chaque ligne, saisissez le <b>temps</b> où la phrase commence (<code>75000</code> ou <code>1:15</code>) '
        'et la <b>traduction</b>. Le nom du son, la couleur et la priorité viennent de la version anglaise et peuvent être modifiés.</p>'
        '<h3>Raccourcis</h3><ul>'
        '<li><b>Tab / Maj+Tab</b> — temps → traduction → temps de la ligne suivante</li>'
        '<li><b>Entrée</b> — valider et descendre d’une ligne (dans le panneau du bas : clé suivante)</li>'
        '<li><b>F2</b> ou double-clic — modifier une cellule ; double-clic sur la couleur pour en choisir une</li>'
        '<li><b>F3</b> — prochaine non traduite, <b>F4</b> — prochaine trop longue</li>'
        '<li><b>Ctrl+Inser</b> — ajouter une section de même nom (scindez une phrase trop longue en deux)</li>'
        '<li><b>Ctrl+Maj+Inser</b> — section avec un autre nom ; <b>Ctrl+Maj+Suppr</b> — supprimer la section</li>'
        '<li><b>Ctrl+Z / Ctrl+Y</b> — annuler / rétablir, <b>Ctrl+S</b> — enregistrer, <b>Ctrl+F</b> — rechercher</li></ul>'
        '<h3>Sections liées</h3>'
        '<p>Le même audio est souvent décrit plusieurs fois : dans generic.ccscript, dans un fichier de niveau, '
        'sous forme de nom de shader et de chemin de fichier. Ces sections (<b>même clé et même temps</b>, repérées par ↔ dans la '
        'colonne « Lien ») changent ensemble — temps, priorité, couleur, insertion et suppression. '
        'Le texte est partagé par la clé elle-même. Désactiver : Outils → Lier les sections identiques.</p>'
        '<h3>Nouvelles sections et clés</h3>'
        '<p>Une nouvelle section reçoit une clé de la même catégorie (<code>#cc_pda_…</code>) avec le <b>premier numéro libre</b> '
        '(vérifié dans le .lang et la base anglaise) ; une entrée vide est ajoutée au .lang juste après la clé de la section '
        'voisine. Supprimer une section retire sa clé du .lang si elle n’est plus utilisée ailleurs.</p>'
        '<h3>Conseils</h3><ul>'
        '<li>Temps en jaune = encore identique à l’anglais (ignorez-le s’il est réellement identique).</li>'
        '<li>Limite de caractères : Outils → Paramètres. Point rouge dans la colonne « Longueur » et dans la liste des niveaux.</li>'
        '<li>« Autres clés » : textes absents de tout .ccscript (armes, ennemis, sons, répliques de combat…).</li>'
        '<li>Outils → Vérifier le projet liste les problèmes et permet d’y accéder.</li>'
        '<li>Seuls les fichiers modifiés sont écrits à l’enregistrement.</li></ul>'),
}

PL = {
    'app_title': 'Edytor napisów Doom BFA',
    'ok': 'OK',
    'cancel': 'Anuluj',
    'close': 'Zamknij',
    'browse': 'Przeglądaj…',
    'create': 'Utwórz',
    'toolbar': 'Pasek narzędzi',
    'levels': 'Poziomy (pliki .ccscript)',
    'other_keys': 'Pozostałe klucze',
    'welcome': 'Utwórz nowy projekt napisów na podstawie angielskich\nlub otwórz istniejący projekt.',
    'progress': 'Przetłumaczone klucze: {0} / {1}  ({2:.1f}%)',

    'menu_file': '&Plik',
    'menu_edit': '&Edycja',
    'menu_view': '&Widok',
    'menu_tools': '&Narzędzia',
    'menu_help': 'P&omoc',
    'act_new': 'Nowy projekt…',
    'act_open': 'Otwórz projekt…',
    'act_recent': 'Ostatnie projekty',
    'recent_none': '(pusto)',
    'act_save': 'Zapisz',
    'act_quit': 'Zakończ',
    'act_undo': 'Cofnij',
    'act_redo': 'Ponów',
    'act_ins_same': '+ Sekcja (ta sama nazwa)',
    'act_ins_new': '+ Sekcja (nowa nazwa)',
    'act_delete': 'Usuń sekcję',
    'act_color': 'Zmień kolor…',
    'act_next_empty': 'Następna nieprzetłumaczona',
    'act_next_long': 'Następna zbyt długa',
    'act_find': 'Znajdź',
    'act_link': 'Łącz identyczne sekcje',
    'act_check': 'Sprawdź projekt…',
    'act_settings': 'Ustawienia…',
    'act_help': 'Jak używać',
    'act_about': 'O programie',
    'act_copy_key': 'Kopiuj klucz',
    'view_time_clock': 'Czas: MM:SS',
    'view_time_ms': 'Czas: milisekundy',
    'view_columns': 'Kolumny',
    'tip_ins_same': 'Kolejny napis tego samego dźwięku tuż po bieżącym (dla długich zdań). '
                    'Kluczem jest pierwszy wolny numer.',
    'tip_ins_new': 'Sekcja dla innego dźwięku (zapyta o nazwę). Tylko w tym pliku.',
    'tip_delete': 'Usuń sekcję wraz z kluczem w .lang (Ctrl+Z cofa)',
    'tip_color_act': 'Wybierz kolor tekstu tego napisu',
    'tip_next_empty': 'Przejdź do następnego klucza bez tłumaczenia (cały projekt)',
    'tip_next_long': 'Przejdź do następnego tekstu przekraczającego limit',
    'tip_link_setting': 'Sekcje o tym samym kluczu i czasie (generic.ccscript, pliki poziomów, '
                        'bliźniaki shader/ścieżka pliku) zmieniają się razem: czas, priorytet, kolor, '
                        'dodawanie i usuwanie.',

    'col_num': '#',
    'col_name': 'Dźwięk (name)',
    'col_color': 'Kolor',
    'col_prio': 'Prior.',
    'col_time': 'Czas',
    'col_etime': 'Czas ang.',
    'col_eng': 'Tekst angielski',
    'col_text': 'Tłumaczenie',
    'col_len': 'Długość',
    'col_key': 'Klucz',
    'col_link': 'Link',
    'tip_color': 'RGB {0}, {1}, {2}\nKliknij dwukrotnie, aby zmienić',
    'tip_time': 'Milisekundy (75000) lub MM:SS (1:15, 1:15.5)',
    'tip_time_same': 'Nadal taki sam jak w wersji angielskiej — sprawdź go',
    'tip_len': 'Znaki / limit ({0}). Czerwona kropka — tekst nie zmieści się na ekranie.',
    'tip_link': 'Ta sama sekcja występuje też w: {0}',
    'detail_eng': 'Angielski:',
    'detail_tr': 'Tłumaczenie:',
    'count_limit': '{0} / {1} zn.',
    'count_plain': '{0} zn.',

    'filter_placeholder': 'Szukaj w dźwięku, kluczu, tekście angielskim i tłumaczeniu…',
    'cb_empty': 'tylko nieprzetłumaczone',
    'cb_long': 'tylko zbyt długie',
    'cb_time': 'czas niezmieniony',
    'cb_time_tip': 'Wiersze, w których czas nadal równa się angielskiemu',

    'ask_save': 'Są niezapisane zmiany. Zapisać je?',
    'new_title': 'Nowy projekt napisów',
    'new_hint': 'Wszystkie pliki .ccscript i .lang zostaną utworzone na podstawie angielskich napisów.',
    'new_lang': 'Nazwa języka:',
    'new_folder': 'Folder projektu:',
    'new_base': 'Baza angielska: {0}',
    'new_err_base': 'Nie znaleziono bazy angielskiej (cc/english i strings/english_cc.lang). '
                    'Wskaż ją w Narzędzia → Ustawienia.',
    'new_err_lang': 'Nazwa: litery łacińskie, cyfry i „_”, zaczynająca się od litery (np. german).',
    'new_err_exists': 'Folder już istnieje i nie jest pusty:\n{0}',
    'new_will_create': 'Zostanie utworzone:\n{0}\n{1}',
    'open_title': 'Otwórz projekt',
    'open_choose': 'Wybierz projekt:',
    'err_no_project': 'W tym folderze nie ma projektu napisów (cc/<język> i strings/<język>_cc.lang):\n{0}',
    'err_open': 'Nie udało się otworzyć projektu:\n{0}',
    'err_create': 'Nie udało się utworzyć projektu:\n{0}',
    'err_save': 'Nie udało się zapisać:\n{0}',
    'err_time': 'Nie można odczytać czasu „{0}”.\nDozwolone: milisekundy (75000) lub MM:SS (1:15, 1:15.5).',
    'err_key_format': 'Klucz musi wyglądać tak: #cc_<kategoria>_<numer>, np. #cc_pda_00000000418.',
    'err_key_exists': 'Taki klucz już istnieje.',
    'ins_new_title': 'Nowa sekcja',
    'ins_new_prompt': 'Nazwa dźwięku (name) dla nowej sekcji:',
    'del_title': 'Usuń sekcję',
    'del_linked': 'Ta sama sekcja istnieje jeszcze w {0} miejscach: {1}.\nUsunąć wszędzie czy tylko tutaj?',
    'del_all': 'Usuń wszędzie ({0})',
    'del_one': 'Tylko tutaj',
    'pick_color': 'Kolor napisu',
    'recolor_all': 'Stary kolor jest nadal używany w {0} innych sekcjach.\nZastąpić go nowym wszędzie?',
    'status_saved': 'Zapisane pliki: {0}  ({1})',
    'status_created': 'Utworzono projekt: {0}. Wpisz czasy i tłumaczenia, a następnie zapisz (Ctrl+S).',
    'status_opened': 'Otwarto: {0}',
    'status_warnings': 'Projekt otwarty z uwagami: {0} (Narzędzia → Sprawdź projekt)',
    'status_inserted': 'Dodano sekcję: {0}',
    'status_deleted': 'Usunięte sekcje: {0}  (Ctrl+Z cofa)',
    'status_link_on': 'Identyczne sekcje są połączone',
    'status_link_off': 'Łączenie wyłączone: zmienia się tylko wybrana sekcja',
    'status_nothing_more_empty': 'Nie ma już nieprzetłumaczonych kluczy',
    'status_nothing_more_long': 'Brak tekstów powyżej limitu',

    'settings_title': 'Ustawienia',
    'set_limit': 'Maks. długość napisu (znaki):',
    'set_limit_tip': 'Około 155 dla angielskiej czcionki gry. Właściwą wartość dla swojej czcionki sprawdź w grze.',
    'set_fmt': 'Format czasu:',
    'fmt_clock': 'MM:SS (1:15)',
    'fmt_ms': 'Milisekundy (75000)',
    'set_link': 'Łącz identyczne sekcje',
    'set_english': 'Folder bazy angielskiej:',
    'set_ui': 'Język interfejsu:',
    'ui_auto': 'Automatycznie',
    'set_restart': 'Język interfejsu zostanie zastosowany po ponownym uruchomieniu.',

    'check_title': 'Sprawdzanie projektu',
    'check_level': 'Plik',
    'check_message': 'Uwaga',
    'check_hint': 'Kliknij dwukrotnie wiersz, aby przejść do miejsca.',
    'check_summary': 'Przetłumaczone klucze: {0} z {1}.  Błędy: {2}, ostrzeżenia: {3}, uwagi: {4}.',
    'issue_ccscript': 'Plik .ccscript: {0}',
    'issue_missing_key': 'Klucz jest używany w .ccscript, ale brakuje go w .lang (dodano pusty)',
    'issue_lang_dup': 'Klucz powtarza się w .lang (zachowano ostatnią niepustą wartość)',
    'issue_lang_bad_line': 'Nieczytelny wiersz .lang: {0}',
    'issue_lang_unterminated': 'Wiersz .lang bez zamykającego cudzysłowu',
    'issue_lang_trailing': 'Dodatkowe znaki po zamykającym cudzysłowie (zostaną poprawione przy zapisie)',
    'issue_too_long': 'Tekst dłuższy niż limit: {0}',
    'issue_time_backwards': 'Czas biegnie wstecz: {0}',
    'issue_time_conflict': 'Ten sam klucz ma różne czasy w różnych sekcjach: {0} ms. Może być zamierzone.',

    'help_title': 'Jak używać',
    'about_text': 'Edytor napisów Doom BFA\nTworzy napisy w innych językach na podstawie angielskich.',
    'help_html': (
        '<h3>Przebieg pracy</h3>'
        '<p>Po lewej są poziomy (pliki .ccscript). <b>12/20</b> = przetłumaczone sekcje poziomu. '
        'Zielony: poziom gotowy, czerwona kropka: któryś tekst jest zbyt długi.</p>'
        '<p>W każdym wierszu wpisz <b>czas</b>, w którym zaczyna się zdanie (<code>75000</code> lub <code>1:15</code>), '
        'oraz <b>tłumaczenie</b>. Nazwa dźwięku, kolor i priorytet pochodzą z wersji angielskiej i można je zmieniać.</p>'
        '<h3>Skróty klawiszowe</h3><ul>'
        '<li><b>Tab / Shift+Tab</b> — czas → tłumaczenie → czas następnego wiersza</li>'
        '<li><b>Enter</b> — zatwierdź i przejdź wiersz niżej (w dolnym panelu: następny klucz)</li>'
        '<li><b>F2</b> lub podwójne kliknięcie — edycja komórki; podwójne kliknięcie koloru otwiera wybór koloru</li>'
        '<li><b>F3</b> — następna nieprzetłumaczona, <b>F4</b> — następna zbyt długa</li>'
        '<li><b>Ctrl+Ins</b> — dodaj sekcję o tej samej nazwie (podziel zbyt długie zdanie na dwie części)</li>'
        '<li><b>Ctrl+Shift+Ins</b> — sekcja o innej nazwie; <b>Ctrl+Shift+Del</b> — usuń sekcję</li>'
        '<li><b>Ctrl+Z / Ctrl+Y</b> — cofnij / ponów, <b>Ctrl+S</b> — zapisz, <b>Ctrl+F</b> — szukaj</li></ul>'
        '<h3>Połączone sekcje</h3>'
        '<p>To samo nagranie bywa opisane kilka razy: w generic.ccscript, w pliku poziomu, '
        'jako nazwa shadera i jako ścieżka pliku. Takie sekcje (<b>ten sam klucz i ten sam czas</b>, oznaczone ↔ w kolumnie '
        '„Link”) zmieniają się razem — czas, priorytet, kolor, dodawanie i usuwanie. '
        'Tekst jest wspólny dzięki samemu kluczowi. Wyłączenie: Narzędzia → Łącz identyczne sekcje.</p>'
        '<h3>Nowe sekcje i klucze</h3>'
        '<p>Nowa sekcja dostaje klucz tej samej kategorii (<code>#cc_pda_…</code>) z <b>pierwszym wolnym numerem</b> '
        '(sprawdzanym w .lang i w bazie angielskiej); pusty wpis jest dodawany do .lang zaraz po kluczu sąsiedniej sekcji. '
        'Usunięcie sekcji usuwa jej klucz z .lang, o ile nie jest już nigdzie potrzebny.</p>'
        '<h3>Wskazówki</h3><ul>'
        '<li>Żółty czas = nadal taki sam jak angielski (zignoruj, jeśli rzeczywiście jest taki sam).</li>'
        '<li>Limit znaków: Narzędzia → Ustawienia. Czerwona kropka w kolumnie „Długość” i na liście poziomów.</li>'
        '<li>„Pozostałe klucze” to teksty, których nie używa żaden .ccscript (broń, przeciwnicy, dźwięki, okrzyki bojowe…).</li>'
        '<li>Narzędzia → Sprawdź projekt wyświetla problemy i przechodzi do nich.</li>'
        '<li>Przy zapisie zapisywane są tylko zmienione pliki.</li></ul>'),
}

MORE = {'de': DE, 'fr': FR, 'pl': PL}
