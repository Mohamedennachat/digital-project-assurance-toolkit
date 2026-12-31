RANK = {"Green": 0, "Amber": 1, "Red": 2}


def need_rag(severities):
    """Red if any open High finding, Amber if only Medium, otherwise Green."""
    if "High" in severities:
        return "Red"
    if "Medium" in severities:
        return "Amber"
    return "Green"


def overall_rag(rags):
    """The project status is the worst RAG across all needs."""
    if not rags:
        return "Green"
    return max(rags, key=RANK.__getitem__)