#!/usr/bin/env python3
# generate_mapping_pdf.py
#
# Script Python pour générer un PDF décrivant tous les flows et sous-flows
# (y compris ressources, situation familiale, enfants, indemnisation chômage)
# à partir de logementMapping.json. Utilise reportlab.

import os
import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

def generate_pdf(mapping_path, output_pdf):
    # Charger le mapping JSON
    with open(mapping_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Configuration du document
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    styles = getSampleStyleSheet()
    story = []

    # Titre principal
    story.append(Paragraph("Mapping du Formulaire Logement CAF", styles['Title']))
    story.append(Spacer(1, 12))

    # Champs communs
    story.append(Paragraph("Champs Communs", styles['Heading2']))
    for field in data.get('commun', []):
        texte = (
            f"<b>{field['key']}</b> "
            f"({field['type']}, "
            f"{'obligatoire' if field['required'] else 'optionnel'}): "
            f"{field['label']}"
        )
        story.append(Paragraph(texte, styles['BodyText']))
    story.append(PageBreak())

    # Parcours des types de logement
    for logement in data.get('typeLogement', []):
        node = data['flow'].get(logement, {})
        story.append(Paragraph(f"Type de logement : {logement}", styles['Heading2']))
        story.append(Spacer(1, 8))

        # 1) Fields spécifiques au type (loyers / redevances / statut / sousType)
        if 'statut' in node:
            story.append(Paragraph("Statut & Option Meublé", styles['Heading3']))
            for statut in node['statut']:
                sub = node['sousFlow'].get(statut, {})
                story.append(Paragraph(f"- {statut}", styles['BodyText']))
                if 'meuble' in sub:
                    for flag in sub['meuble']:
                        lbl = "Oui" if flag else "Non"
                        story.append(Paragraph(f"  • Meublé : {lbl}", styles['BodyText']))
                        champs = sub['fields'].get(str(flag).lower(), [])
                        for fld in champs:
                            txt = (
                                f"<b>{fld['key']}</b> "
                                f"({fld['type']}, "
                                f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                                f"{fld['label']}"
                            )
                            story.append(Paragraph(f"    - {txt}", styles['BodyText']))
                elif 'fields' in sub:
                    for fld in sub['fields']:
                        txt = (
                            f"<b>{fld['key']}</b> "
                            f"({fld['type']}, "
                            f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                            f"{fld['label']}"
                        )
                        story.append(Paragraph(f"  - {txt}", styles['BodyText']))
                story.append(Spacer(1, 6))

        elif 'sousType' in node:
            story.append(Paragraph("CROUS", styles['Heading3']))
            story.append(Paragraph("Sous-types :", styles['BodyText']))
            for st in node['sousType']:
                story.append(Paragraph(f"  - {st}", styles['BodyText']))
            story.append(Spacer(1, 6))
            story.append(Paragraph("Champs :", styles['Heading3']))
            for fld in node.get('fields', []):
                txt = (
                    f"<b>{fld['key']}</b> "
                    f"({fld['type']}, "
                    f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                    f"{fld['label']}"
                )
                story.append(Paragraph(f"- {txt}", styles['BodyText']))
            story.append(Spacer(1, 6))

        elif 'meuble' in node and isinstance(node.get('fields'), dict):
            story.append(Paragraph("Chambre – Option Meublé", styles['Heading3']))
            for flag in node['meuble']:
                lbl = "Oui" if flag else "Non"
                story.append(Paragraph(f"- Meublé : {lbl}", styles['BodyText']))
                champs = node['fields'].get(str(flag).lower(), [])
                for fld in champs:
                    txt = (
                        f"<b>{fld['key']}</b> "
                        f"({fld['type']}, "
                        f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                        f"{fld['label']}"
                    )
                    story.append(Paragraph(f"  - {txt}", styles['BodyText']))
            story.append(Spacer(1, 6))

        else:
            story.append(Paragraph("Champs", styles['Heading3']))
            for fld in node.get('fields', []):
                txt = (
                    f"<b>{fld['key']}</b> "
                    f"({fld['type']}, "
                    f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                    f"{fld['label']}"
                )
                story.append(Paragraph(f"- {txt}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 2) Situation familiale
        if 'situationFamiliale' in node:
            story.append(Paragraph("Situation familiale", styles['Heading3']))
            for sit in node['situationFamiliale']:
                lbl = "En couple" if sit == "couple" else "Seul(e)"
                story.append(Paragraph(f"- {lbl}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 3) Conjoint (si couple)
        if 'conjointSituationActuelle' in node:
            story.append(Paragraph("Votre conjoint est actuellement", styles['Heading3']))
            for cs in node['conjointSituationActuelle']:
                story.append(Paragraph(f"- {cs}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 4) Ressources nettes
        if 'resourcesNettes' in node:
            story.append(Paragraph("Ressources nettes imposables (12 mois)", styles['Heading3']))
            for res in node['resourcesNettes']:
                story.append(Paragraph(f"- {res}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 5) Indemnisation chômage (si applicable)
        if 'indemnisationChomage' in node:
            ic = node['indemnisationChomage']
            story.append(Paragraph(ic['label'], styles['Heading3']))
            story.append(Paragraph(f"- Type : {ic['type']} {'(obligatoire)' if ic['required'] else ''}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 6) Conjoint indemnisation (si applicable)
        if 'conjointIndemnisationChomage' in node:
            cc = node['conjointIndemnisationChomage']
            story.append(Paragraph(cc['label'], styles['Heading3']))
            story.append(Paragraph(f"- Type : {cc['type']} {'(obligatoire)' if cc['required'] else ''}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 7) Nombre d'enfants
        if 'nombreEnfants' in node:
            nf = node['nombreEnfants']
            story.append(Paragraph(nf['label'], styles['Heading3']))
            story.append(Paragraph(f"- Type : {nf['type']} {'(obligatoire)' if nf['required'] else ''}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # 8) Flow enfants
        if 'enfantFlow' in node:
            ef = node['enfantFlow']
            story.append(Paragraph("Bloc enfants (pour chaque enfant)", styles['Heading3']))

            # Âge <21 ?
            story.append(Paragraph("Votre enfant a moins de 21 ans ?", styles['BodyText']))
            for flag in ef['ageMoins21']:
                lbl = "Oui" if flag else "Non"
                story.append(Paragraph(f"- {lbl}", styles['BodyText']))
            story.append(Spacer(1, 6))

            # Si <21 ans : revenu >4500 ?
            sub_true = ef['sousFlow']['true']
            story.append(Paragraph("Si <21 ans : revenu > 4500 € ?", styles['BodyText']))
            for flag in sub_true['revenuPlus4500']:
                lbl = "Oui" if flag else "Non"
                story.append(Paragraph(f"- {lbl}", styles['BodyText']))
            story.append(Spacer(1, 6))

            # Montant des ressources
            montant_node = sub_true['sousFlow']['true']
            if 'fields' in montant_node:
                story.append(Paragraph("Montant des ressources de l'enfant", styles['Heading4']))
                for fld in montant_node['fields']:
                    txt = (
                        f"<b>{fld['key']}</b> "
                        f"({fld['type']}, "
                        f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                        f"{fld['label']}"
                    )
                    story.append(Paragraph(f"- {txt}", styles['BodyText']))
                story.append(Spacer(1, 6))

            # Statut de l'enfant
            story.append(Paragraph("Statut de l'enfant", styles['Heading4']))
            opts = sub_true.get('statut', []) or ef['sousFlow']['false'].get('statut', [])
            for st in opts:
                story.append(Paragraph(f"- {st}", styles['BodyText']))
            story.append(Spacer(1, 12))

        # Saut de page pour le suivant
        story.append(PageBreak())

    # Génération du PDF
    doc.build(story)
    print(f"PDF généré : {output_pdf}")

if __name__ == '__main__':
    script_dir = os.getcwd()
    mapping_file = os.path.join(script_dir, 'logementMapping.json')
    output_file = os.path.join(script_dir, 'logement_mapping.pdf')
    generate_pdf(mapping_file, output_file)
