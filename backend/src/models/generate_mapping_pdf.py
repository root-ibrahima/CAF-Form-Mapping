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
    doc = SimpleDocTemplate(output_pdf, pagesize=A4,
                            rightMargin=40, leftMargin=40,
                            topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = []

    # Titre principal
    story.append(Paragraph("Mapping du Formulaire Logement CAF", styles['Title']))
    story.append(Spacer(1, 12))

    # Champs communs
    story.append(Paragraph("Champs Communs", styles['Heading2']))
    for field in data.get('commun', []):
        text = f"<b>{field['key']}</b> ({field['type']}, {'obligatoire' if field['required'] else 'optionnel'}): {field['label']}"
        story.append(Paragraph(text, styles['BodyText']))
    story.append(PageBreak())

    # Parcours de chaque type de logement
    for logement in data.get('typeLogement', []):
        node = data['flow'].get(logement, {})
        story.append(Paragraph(f"Type de logement : {logement}", styles['Heading2']))
        story.append(Spacer(1, 8))

        # Cas appartementMaison
        if 'statut' in node:
            story.append(Paragraph("Statut", styles['Heading3']))
            for statut in node['statut']:
                story.append(Paragraph(f"- {statut}", styles['BodyText']))
            story.append(Spacer(1, 8))
            for sous, subnode in node.get('sousFlow', {}).items():
                story.append(Paragraph(f"Sous-Flow : {sous}", styles['Heading3']))
                # Option meuble
                if 'meuble' in subnode:
                    story.append(Paragraph("Option Meublé ?", styles['Heading4']))
                    for flag in subnode['meuble']:
                        story.append(Paragraph(f"- {flag}", styles['BodyText']))
                        # Correction pour gérer correctement les clés booléennes
                        field_key = str(flag).lower() if isinstance(flag, bool) else str(flag)
                        try:
                            if field_key in subnode['fields']:
                                fields_list = subnode['fields'][field_key]
                            else:
                                # Si la clé n'existe pas en minuscule, essayer avec la version Python (majuscule)
                                fields_list = subnode['fields'][str(flag)]
                                
                            for fld in fields_list:
                                txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                                story.append(Paragraph(txt, styles['BodyText']))
                        except KeyError as e:
                            error_msg = f"Attention: Aucun champ trouvé pour la valeur '{flag}' ({type(flag).__name__}). Clés disponibles: {list(subnode['fields'].keys())}"
                            story.append(Paragraph(error_msg, styles['BodyText']))
                            print(error_msg)
                # Colocation ou autres champs simples
                elif 'fields' in subnode:
                    story.append(Paragraph("Champs", styles['Heading4']))
                    for fld in subnode['fields']:
                        txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                        story.append(Paragraph(txt, styles['BodyText']))
                story.append(Spacer(1, 12))

        # Cas CROUS
        elif 'sousType' in node:
            story.append(Paragraph("Sous-Types", styles['Heading3']))
            for st in node['sousType']:
                story.append(Paragraph(f"- {st}", styles['BodyText']))
            story.append(Spacer(1, 8))
            story.append(Paragraph("Champs", styles['Heading3']))
            for fld in node.get('fields', []):
                txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                story.append(Paragraph(txt, styles['BodyText']))
            story.append(Spacer(1, 12))

        # Cas chambre
        elif 'meuble' in node and isinstance(node['fields'], dict):
            story.append(Paragraph("Option Meublé ?", styles['Heading3']))
            for flag in node['meuble']:
                story.append(Paragraph(f"- {flag}", styles['BodyText']))
                # Correction pour gérer correctement les clés booléennes
                field_key = str(flag).lower() if isinstance(flag, bool) else str(flag)
                try:
                    if field_key in node['fields']:
                        fields_list = node['fields'][field_key]
                    else:
                        # Si la clé n'existe pas en minuscule, essayer avec la version Python (majuscule)
                        fields_list = node['fields'][str(flag)]
                        
                    for fld in fields_list:
                        txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                        story.append(Paragraph(txt, styles['BodyText']))
                except KeyError as e:
                    error_msg = f"Attention: Aucun champ trouvé pour la valeur '{flag}' ({type(flag).__name__}). Clés disponibles: {list(node['fields'].keys())}"
                    story.append(Paragraph(error_msg, styles['BodyText']))
                    print(error_msg)
            story.append(Spacer(1, 12))

        # Cas maisonRetraite
        elif 'conventionne' in node:
            story.append(Paragraph("Conventionné", styles['Heading3']))
            for flag in node['conventionne']:
                story.append(Paragraph(f"- {flag}", styles['BodyText']))
            story.append(Spacer(1, 8))
            story.append(Paragraph("Champs", styles['Heading3']))
            for fld in node.get('fields', []):
                txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                story.append(Paragraph(txt, styles['BodyText']))
            story.append(Spacer(1, 12))

        # Cas générique (foyer, residenceSociale, etc.)
        else:
            story.append(Paragraph("Champs", styles['Heading3']))
            for fld in node.get('fields', []):
                txt = f"<b>{fld['key']}</b> ({fld['type']}, {'obligatoire' if fld['required'] else 'optionnel'}): {fld['label']}"
                story.append(Paragraph(txt, styles['BodyText']))
            story.append(Spacer(1, 12))

        story.append(PageBreak())

    # Générer le PDF
    doc.build(story)
    print(f"PDF généré dans : {output_pdf}")

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mapping_file = os.path.join(script_dir, 'logementMapping.json')
    output_file  = os.path.join(script_dir, 'logement_mapping.pdf')
    generate_pdf(mapping_file, output_file)
