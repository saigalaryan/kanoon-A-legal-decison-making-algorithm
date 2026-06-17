import {useState} from "react";
import toast from "react-hot-toast";
import {Download, Loader2} from "lucide-react";
import {downloadPdf} from "../utils/api";

export default function PDFDownload({sessionId}) {
  const [loading, setLoading] = useState(false);

  async function handleDownload() {
    if (!sessionId || loading) return;
    setLoading(true);
    try {
      const blob = await downloadPdf(sessionId);
      if (!blob || blob.size === 0) {
        throw new Error("The PDF report was empty. Please run the analysis again.");
      }
      const url = URL.createObjectURL(new Blob([blob], {type: "application/pdf"}));
      const link = document.createElement("a");
      link.href = url;
      link.download = `kanoon-${sessionId}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (error) {
      toast.error(error.message || "Could not download PDF");
    } finally {
      setLoading(false);
    }
  }

  return (
    <button className="btn-gold inline-flex items-center gap-2" onClick={handleDownload} disabled={loading || !sessionId}>
      {loading ? <Loader2 className="animate-spin" size={18}/> : <Download size={18}/>}
      {loading ? "Preparing PDF" : "Download PDF Report"}
    </button>
  );
}
