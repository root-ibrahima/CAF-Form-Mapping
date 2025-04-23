#!/usr/bin/env python3
# generate_mapping_pdf.py
#
# Script Python pour générer un PDF décrivant tous les flows et sous-flows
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

        # Cas appartementMaison & colocation
        if 'statut' in node:
            story.append(Paragraph("Statut & Option Meublé", styles['Heading3']))
            for statut in node['statut']:
                sub = node['sousFlow'].get(statut, {})
                story.append(Paragraph(f"- {statut}", styles['BodyText']))
                if 'meuble' in sub:
                    for flag in sub['meuble']:
                        lbl = "Oui" if flag else "Non"
                        story.append(Paragraph(f"  • Meublé : {lbl}", styles['BodyText']))
                        for fld in sub['fields'][str(flag).lower()]:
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

        # Cas CROUS
        elif 'sousType' in node:
            story.append(Paragraph("CROUS", styles['Heading3']))
            for st in node['sousType']:
                story.append(Paragraph(f"- Sous-type : {st}", styles['BodyText']))
            story.append(Spacer(1, 6))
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

        # Cas chambre
        elif 'meuble' in node and isinstance(node['fields'], dict):
            story.append(Paragraph("Chambre – Option Meublé", styles['Heading3']))
            for flag in node['meuble']:
                lbl = "Oui" if flag else "Non"
                story.append(Paragraph(f"- Meublé : {lbl}", styles['BodyText']))
                for fld in node['fields'][str(flag).lower()]:
                    txt = (
                        f"<b>{fld['key']}</b> "
                        f"({fld['type']}, "
                        f"{'obligatoire' if fld['required'] else 'optionnel'}): "
                        f"{fld['label']}"
                    )
                    story.append(Paragraph(f"  - {txt}", styles['BodyText']))
            story.append(Spacer(1, 6))

        # Cas maisonRetraite
        elif 'conventionne' in node:
            story.append(Paragraph("Maison de Retraite", styles['Heading3']))
            for flag in node['conventionne']:
                story.append(Paragraph(f"- Conventionné : {flag}", styles['BodyText']))
            story.append(Spacer(1, 6))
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

        # Cas foyer / residenceSociale / autres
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

        story.append(PageBreak())

    # Génération du PDF
    doc.build(story)

if __name__ == '__main__':
    script_dir   = os.getcwd()
    mapping_file = os.path.join(script_dir, 'logementMapping.json')
    output_file  = os.path.join(script_dir, 'logement_mapping.pdf')
    generate_pdf(mapping_file, output_file)
    print(f"PDF généré : {output_file}")