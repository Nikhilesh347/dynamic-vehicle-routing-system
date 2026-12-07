"""Bhubaneswar road and transit station network dataset."""

from src.graph import RoadGraph, Station


def build_bhubaneswar_network() -> RoadGraph:
    """Create and populate the Bhubaneswar navigation graph."""
    graph = RoadGraph()

    stations = [
        Station("MC", "Master Canteen (Railway Station)", "Central", "Main rail hub"),
        Station("AP", "Biju Patnaik International Airport", "South-West", "Airport terminal"),
        Station("KP", "Kalpana Square", "Central", "Junction near State Museum"),
        Station("LT", "Lingaraj Temple (Old Town)", "South", "Historic Old Town hub"),
        Station("KG", "Khandagiri Square", "West", "NH-16 junction & caves"),
        Station("BM", "Baramunda ISBT", "West", "Inter-State Bus Terminal"),
        Station("NP", "Nayapalli (CRP Square)", "West-Central", "Residential & commercial hub"),
        Station("JV", "Jaydev Vihar Square", "North-Central", "Major IT/institutional junction"),
        Station("AV", "Acharya Vihar Square", "Central", "NH-16 & Sachivalaya Marg hub"),
        Station("VV", "Vani Vihar (Utkal University)", "North-East", "University & NH-16 junction"),
        Station("RG", "Rasulgarh Square", "East", "Industrial & eastern NH-16 hub"),
        Station("PT", "Patia Square", "North", "Tech corridor & residential hub"),
        Station("KT", "KIIT Square", "North", "University & Infocity approach"),
        Station("IC", "Infocity Square", "North", "IT SEZ & tech parks"),
        Station("NK", "Nandankanan Zoological Park", "Far North", "Zoo & botanical hub"),
        Station("CV", "C. V. Raman Global University (Janla)", "South-West", "University campus on NH-16"),
    ]

    for station in stations:
        graph.add_station(station)

    # (source, target, distance_km, base_time_min)
    roads = [
        ("MC", "KP", 1.8, 5),
        ("MC", "AV", 3.6, 9),
        ("MC", "NP", 4.5, 11),
        ("MC", "AP", 4.2, 10),
        ("KP", "LT", 2.9, 8),
        ("KP", "AP", 3.8, 9),
        ("KP", "RG", 5.8, 14),
        ("AP", "KG", 5.5, 13),
        ("AP", "NP", 4.8, 12),
        ("KG", "BM", 2.4, 6),
        ("KG", "CV", 10.5, 18),
        ("BM", "NP", 2.6, 7),
        ("BM", "JV", 4.1, 10),
        ("NP", "JV", 2.2, 6),
        ("NP", "AV", 3.4, 8),
        ("JV", "AV", 2.3, 6),
        ("JV", "PT", 6.8, 15),
        ("AV", "VV", 1.9, 5),
        ("VV", "RG", 3.2, 8),
        ("VV", "PT", 7.4, 16),
        ("RG", "PT", 8.5, 18),
        ("PT", "KT", 1.9, 5),
        ("PT", "IC", 2.8, 7),
        ("KT", "IC", 1.5, 4),
        ("KT", "NK", 4.6, 11),
        ("IC", "NK", 4.2, 10),
        ("JV", "IC", 8.1, 17),
        ("LT", "CV", 13.5, 25),
    ]

    for src, dst, dist, time_min in roads:
        graph.add_road(src, dst, dist, time_min, bidirectional=True)

    return graph
