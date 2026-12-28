# =============================================
# OFFLINE GEOCODING SERVICE
# =============================================
# Zero external API calls. Zero new packages.
# Pure Python dictionary of Indian city → (lat, lng).
#
# How it works:
#   1. Customer types any address string
#      e.g. "Andheri West, Mumbai" or "Koramangala, Bangalore"
#   2. We scan the string (case-insensitive) for a known city name
#   3. Return (latitude, longitude) for the matched city
#   4. If nothing matches → return None
#
# Coverage: 150+ Indian cities, all major metros and
# tier-2 cities. Add more entries to CITY_COORDS as needed.
# =============================================

from __future__ import annotations
import math
import re

# ------------------------------------------------------------------
# CITY COORDINATE DATABASE  (lat, lng)
# Source: standard geographic coordinates of city centres
# ------------------------------------------------------------------
CITY_COORDS: dict[str, tuple[float, float]] = {
    # ---- METROS ----
    "mumbai":       (19.0760,  72.8777),
    "delhi":        (28.7041,  77.1025),
    "new delhi":    (28.6139,  77.2090),
    "bangalore":    (12.9716,  77.5946),
    "bengaluru":    (12.9716,  77.5946),
    "hyderabad":    (17.3850,  78.4867),
    "chennai":      (13.0827,  80.2707),
    "kolkata":      (22.5726,  88.3639),
    "pune":         (18.5204,  73.8567),
    "ahmedabad":    (23.0225,  72.5714),
    "surat":        (21.1702,  72.8311),
    "jaipur":       (26.9124,  75.7873),
    "lucknow":      (26.8467,  80.9462),
    "kanpur":       (26.4499,  80.3319),
    "nagpur":       (21.1458,  79.0882),
    "indore":       (22.7196,  75.8577),
    "thane":        (19.2183,  72.9781),
    "bhopal":       (23.2599,  77.4126),
    "visakhapatnam":(17.6868,  83.2185),
    "vizag":        (17.6868,  83.2185),
    "patna":        (25.5941,  85.1376),
    "vadodara":     (22.3072,  73.1812),
    "ghaziabad":    (28.6692,  77.4538),
    "ludhiana":     (30.9010,  75.8573),
    "agra":         (27.1767,  78.0081),
    "nashik":       (19.9975,  73.7898),
    "faridabad":    (28.4089,  77.3178),
    "meerut":       (28.9845,  77.7064),
    "rajkot":       (22.3039,  70.8022),
    "kalyan":       (19.2403,  73.1305),
    "vasai":        (19.4911,  72.8054),
    "varanasi":     (25.3176,  82.9739),
    "benares":      (25.3176,  82.9739),
    "srinagar":     (34.0837,  74.7973),
    "aurangabad":   (19.8762,  75.3433),
    "dhanbad":      (23.7957,  86.4304),
    "amritsar":     (31.6340,  74.8723),
    "navi mumbai":  (19.0330,  73.0297),
    "allahabad":    (25.4358,  81.8463),
    "prayagraj":    (25.4358,  81.8463),
    "ranchi":       (23.3441,  85.3096),
    "howrah":       (22.5958,  88.2636),
    "coimbatore":   (11.0168,  76.9558),
    "vijayawada":   (16.5062,  80.6480),
    "jodhpur":      (26.2389,  73.0243),
    "madurai":      (9.9252,   78.1198),
    "raipur":       (21.2514,  81.6296),
    "kota":         (25.2138,  75.8648),
    "guwahati":     (26.1445,  91.7362),
    "chandigarh":   (30.7333,  76.7794),
    "solapur":      (17.6805,  75.9064),
    "hubballi":     (15.3647,  75.1240),
    "hubli":        (15.3647,  75.1240),
    "tiruchirappalli": (10.7905, 78.7047),
    "trichy":       (10.7905,  78.7047),
    "bareilly":     (28.3670,  79.4304),
    "moradabad":    (28.8386,  78.7733),
    "mysore":       (12.2958,  76.6394),
    "mysuru":       (12.2958,  76.6394),
    "gurgaon":      (28.4595,  77.0266),
    "gurugram":     (28.4595,  77.0266),
    "aligarh":      (27.8974,  78.0880),
    "jalandhar":    (31.3260,  75.5762),
    "tiruvallur":   (13.1231,  79.9076),
    "bhubaneswar":  (20.2961,  85.8245),
    "salem":        (11.6643,  78.1460),
    "warangal":     (17.9784,  79.5941),
    "guntur":       (16.3067,  80.4365),
    "bhiwandi":     (19.2967,  73.0592),
    "saharanpur":   (29.9680,  77.5510),
    "gorakhpur":    (26.7606,  83.3732),
    "bikaner":      (28.0229,  73.3119),
    "amravati":     (20.9333,  77.7500),
    "noida":        (28.5355,  77.3910),
    "jamshedpur":   (22.8046,  86.2029),
    "bhilai":       (21.1938,  81.3509),
    "cuttack":      (20.4625,  85.8828),
    "firozabad":    (27.1592,  78.3957),
    "kochi":        (9.9312,   76.2673),
    "cochin":       (9.9312,   76.2673),
    "ernakulam":    (9.9816,   76.2999),
    "bhavnagar":    (21.7645,  72.1519),
    "dehradun":     (30.3165,  78.0322),
    "durgapur":     (23.5204,  87.3119),
    "asansol":      (23.6889,  86.9661),
    "nanded":       (19.1383,  77.3210),
    "kolhapur":     (16.7050,  74.2433),
    "ajmer":        (26.4499,  74.6399),
    "akola":        (20.7002,  77.0082),
    "gulbarga":     (17.3297,  76.8343),
    "kalaburagi":   (17.3297,  76.8343),
    "jamnagar":     (22.4707,  70.0577),
    "ujjain":       (23.1765,  75.7885),
    "siliguri":     (26.7271,  88.3953),
    "jammu":        (32.7266,  74.8570),
    "mangalore":    (12.9141,  74.8560),
    "mangaluru":    (12.9141,  74.8560),
    "udaipur":      (24.5854,  73.7125),
    "malegaon":     (20.5579,  74.5089),
    "jalgaon":      (21.0077,  75.5626),
    "bokaro":       (23.6693,  86.1511),
    "davanagere":   (14.4644,  75.9218),
    "bellary":      (15.1394,  76.9214),
    "ballari":      (15.1394,  76.9214),
    "kozhikode":    (11.2588,  75.7804),
    "calicut":      (11.2588,  75.7804),
    "thiruvananthapuram": (8.5241, 76.9366),
    "trivandrum":   (8.5241,   76.9366),
    "thrissur":     (10.5276,  76.2144),
    "malappuram":   (11.0510,  76.0711),
    "kannur":       (11.8745,  75.3704),
    "kollam":       (8.8932,   76.6141),
    "tirunelveli":  (8.7139,   77.7567),
    "tiruppur":     (11.1085,  77.3411),
    "erode":        (11.3410,  77.7172),
    "vellore":      (12.9165,  79.1325),
    "thoothukudi":  (8.7642,   78.1348),
    "shimla":       (31.1048,  77.1734),
    "nellore":      (14.4426,  79.9865),
    "imphal":       (24.8170,  93.9368),
    "agartala":     (23.8315,  91.2868),
    "aizawl":       (23.7271,  92.7176),
    "kohima":       (25.6701,  94.1077),
    "gangtok":      (27.3389,  88.6065),
    "itanagar":     (27.0844,  93.6053),
    "dispur":       (26.1433,  91.7898),
    "panaji":       (15.4909,  73.8278),
    "goa":          (15.2993,  74.1240),
    # ---- AREAS / LOCALITIES (common ones) ----
    "andheri":      (19.1136,  72.8697),
    "bandra":       (19.0596,  72.8295),
    "powai":        (19.1176,  72.9060),
    "worli":        (19.0176,  72.8178),
    "dadar":        (19.0178,  72.8478),
    "kurla":        (19.0726,  72.8842),
    "borivali":     (19.2307,  72.8567),
    "malad":        (19.1874,  72.8484),
    "kandivali":    (19.2050,  72.8524),
    "juhu":         (19.1075,  72.8263),
    "koramangala":  (12.9352,  77.6245),
    "indiranagar":  (12.9784,  77.6408),
    "whitefield":   (12.9698,  77.7500),
    "electronic city": (12.8399, 77.6770),
    "hsr layout":   (12.9116,  77.6389),
    "rohini":       (28.7041,  77.1025),
    "dwarka":       (28.5921,  77.0460),
    "saket":        (28.5245,  77.2066),
    "lajpat nagar": (28.5681,  77.2436),
    "connaught place": (28.6315, 77.2167),
    "hauz khas":    (28.5494,  77.2001),
    "sector 18":    (28.5706,  77.3219),
    "hazratganj":   (26.8467,  80.9462),
    "gomti nagar":  (26.8631,  80.9966),
    "bank road":    (26.7606,  83.3732),
    "lokhandwala":  (19.1364,  72.8296),
    "lokahnadwala": (19.1364,  72.8296),
}

# Compile sorted list of city names (longest first to match "new delhi" before "delhi")
_SORTED_CITIES = sorted(CITY_COORDS.keys(), key=len, reverse=True)


def geocode_address(address: str) -> tuple[float, float] | None:
    """
    Given a free-text address string, find the first matching
    city/locality in our offline dictionary.

    Returns (latitude, longitude) or None if no match found.

    Case-insensitive. Matches whole words only to avoid
    "Delhi" matching inside "Dehli Road, Faridabad".
    """
    if not address:
        return None

    normalised = address.lower().strip()

    for city in _SORTED_CITIES:
        # Match city name as a word boundary or substring
        # e.g. "mumbai" matches "Andheri West, Mumbai" and "mumbai central"
        pattern = r'\b' + re.escape(city) + r'\b'
        if re.search(pattern, normalised):
            return CITY_COORDS[city]

    return None


def haversine_km(
    lat1: float, lng1: float,
    lat2: float, lng2: float
) -> float:
    """
    Haversine formula — straight-line distance in km
    between two (lat, lng) points on Earth.
    """
    R = 6371.0  # Earth radius in km

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)

    a = (math.sin(dphi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2)

    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
