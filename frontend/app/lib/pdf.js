import jsPDF from "jspdf";
import autoTable from "jspdf-autotable";

// paper.meta = { examBoard, grade, numQuestions, selectedTopics, generatedAt, paperId }
// paper.questions = [ { display, steps, mark_scheme, final_answer, marks } ]

export function downloadPaperPDF(paper, opts = { includeSolutions: true, filename: undefined }) {
    const { includeSolutions, filename } = opts;
    const doc = new jsPDF();

    // Header
    doc.setFont("Helvetica", "bold");
    doc.setFontSize(18);
    doc.text("AI GCSE Maths – Practice Paper", 14, 18);

    doc.setFontSize(11);
    doc.setFont("Helvetica", "normal");
    const meta = paper.meta;
    const subtitle = [
        `Exam board: ${meta.examBoard}`,
        `Grade (9–1): ${meta.grade}`,
        `Questions: ${paper.questions.length}`,
        meta.generatedAt ? `Generated: ${meta.generatedAt}` : "",
        meta.paperId ? `Paper ID: ${meta.paperId}` : ""
    ]
        .filter(Boolean)
        .join("   |   ");
    doc.text(subtitle, 14, 26);

    if (meta.selectedTopics && meta.selectedTopics.length) {
        doc.setFontSize(10);
        doc.text(`Topics: ${meta.selectedTopics.join(", ")}`, 14, 32);
    }

    // Section: Questions
    let y = 40;
    doc.setFontSize(14);
    doc.setFont("Helvetica", "bold");
    doc.text("Questions", 14, y);
    y += 6;

    doc.setFont("Helvetica", "normal");
    doc.setFontSize(12);

    paper.questions.forEach((q, i) => {
        const qTitle = `${i + 1}. (${q.marks} mark${q.marks === 1 ? "" : "s"})`;
        doc.setFont("Helvetica", "bold");
        doc.text(qTitle, 14, y);
        doc.setFont("Helvetica", "normal");

        const split = doc.splitTextToSize(q.display, 180);
        y += 6;
        split.forEach((line) => {
            if (y > 280) {
                doc.addPage();
                y = 20;
            }
            doc.text(line, 20, y);
            y += 6;
        });

        if (!includeSolutions) {
            y += 10;
            if (y > 280) {
                doc.addPage();
                y = 20;
            }
            doc.setDrawColor(200);
            for (let k = 0; k < 6; k++) {
                if (y > 280) {
                    doc.addPage();
                    y = 20;
                }
                doc.line(20, y, 190, y);
                y += 8;
            }
            doc.setDrawColor(0);
            y += 6;
        } else {
            y += 4;
        }

        if (y > 265) {
            doc.addPage();
            y = 20;
        }
    });

    // Solutions section
    if (includeSolutions) {
        doc.addPage();
        y = 20;
        doc.setFontSize(14);
        doc.setFont("Helvetica", "bold");
        doc.text("Worked Solutions & Mark Schemes", 14, y);
        y += 8;

        paper.questions.forEach((q, i) => {
            if (y > 265) {
                doc.addPage();
                y = 20;
            }
            doc.setFont("Helvetica", "bold");
            doc.text(`${i + 1}. Solution`, 14, y);
            y += 6;

            if (q.steps && q.steps.length) {
                autoTable(doc, {
                    startY: y,
                    head: [["Step"]],
                    body: q.steps.map((s) => [s]),
                    theme: "striped",
                    styles: { fontSize: 10, cellPadding: 3 },
                    headStyles: { fillColor: [20, 20, 20] }
                });
                y = doc.lastAutoTable.finalY + 6;
            }

            doc.setFont("Helvetica", "bold");
            doc.text(`Final answer: ${q.final_answer}`, 14, y);
            y += 6;

            if (q.mark_scheme && q.mark_scheme.length) {
                autoTable(doc, {
                    startY: y,
                    head: [["Mark scheme point"]],
                    body: q.mark_scheme.map((m) => [m]),
                    theme: "grid",
                    styles: { fontSize: 10, cellPadding: 3 },
                    headStyles: { fillColor: [0, 122, 204] }
                });
                y = doc.lastAutoTable.finalY + 10;
            } else {
                y += 8;
            }
        });
    }

    // Save file
    const name =
        filename ||
        `gcse-maths-paper_${meta.examBoard}_${meta.grade}_${includeSolutions ? "solutions" : "questions"
        }.pdf`;
    doc.save(name);
}
