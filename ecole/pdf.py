def _echapper_pdf(texte):
    return str(texte).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generer_pdf_simple(eleve, notes, absences, moyenne, matieres_faibles):
    """PDF minimal de secours si WeasyPrint ne trouve pas ses dépendances natives."""
    lignes = [
        "SCOLARIA - Bulletin scolaire",
        f"Eleve: {eleve}",
        f"Classe: {eleve.classe}",
        f"Moyenne: {moyenne}/20",
        f"Absences: {len(absences)}",
        f"Statut: {eleve.statut_prediction()}",
        "",
        "Notes:",
    ]
    lignes += [f"- {note.matiere}: {note.valeur}/20" for note in notes] or ["Aucune note."]
    lignes += ["", "Absences:"]
    lignes += [
        f"- {absence.date}: {'justifiee' if absence.justifiee else 'non justifiee'}"
        for absence in absences
    ] or ["Aucune absence."]
    lignes += ["", "Suggestion IA:"]
    if matieres_faibles:
        lignes.append(f"Cours de soutien recommandes en: {', '.join(matieres_faibles)}.")
    else:
        lignes.append("Aucune matiere faible detectee.")

    commandes = ["BT", "/F1 12 Tf", "50 790 Td"]
    for index, ligne in enumerate(lignes):
        if index:
            commandes.append("0 -18 Td")
        commandes.append(f"({_echapper_pdf(ligne)}) Tj")
    commandes.append("ET")
    stream = "\n".join(commandes).encode("latin-1", errors="replace")

    objets = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for numero, objet in enumerate(objets, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{numero} 0 obj\n".encode())
        pdf.extend(objet)
        pdf.extend(b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objets) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(
        f"trailer << /Size {len(objets) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    )
    return bytes(pdf)
