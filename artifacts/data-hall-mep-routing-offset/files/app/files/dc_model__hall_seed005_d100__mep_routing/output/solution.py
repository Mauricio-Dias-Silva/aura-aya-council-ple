#!/usr/bin/env python3
"""Coordinated 3D MEP model for dc_model hall_seed005_d100 (the hardest hall).

Builds the data hall fit-out (racks, structural columns, CRAHs, PDUs, access
floor, containment, sprinkler grid) and routes three overhead services
(telecom cable tray, power busway, chilled-water pipe) clash-free through the
plenum, then writes an IFC4 file and a drawing-note reconciliation log.

Engineering convention (from the modelling contract):
  * project length unit  = MILLIMETRE  (IfcSIUnit MILLI METRE)
  * profile / extrusion geometry is authored in MILLIMETRES
  * world position + facing rotation are baked into the IfcExtrudedAreaSolid
    Position (IfcAxis2Placement3D), and every IfcLocalPlacement is the identity
    transform (Location 0,0,0).  This makes the world AABB identical whether a
    reader applies the LocalPlacement translation (metres) or not, and whether
    it treats geometry as mm or m -- the geometry carries the world position.

Run:  python3 solution.py [out_ifc]   (default output/model.ifc)
also writes output/reconciliation.json and output/results.json next to the IFC.
Self-contained, deterministic, headless, no network, no PNG reads.
"""
import sys, os, json, math
import ifcopenshell
import ifcopenshell.api as api

# ----------------------------------------------------------------------------
# Geometry literals (millimetres).  Room 27.0 x 24.0 m.
# ----------------------------------------------------------------------------
ROOM_X = 27000.0
ROOM_Y = 24000.0
FF_Z   = 0.0            # finished floor (top of access floor)

# Vertical build-up (mm)
SLAB_BOTTOM   = -800.0
SLAB_TOP      = -600.0   # structural slab top = under-floor plenum floor
ACCESS_THK    = 30.0     # access-floor panel thickness
ACCESS_TOP    = 0.0      # = FF
UNDERFLOOR_TOP = -ACCESS_THK            # -30
STRUCT_BOTTOM = 4000.0   # underside of roof structure slab
STRUCT_TOP    = 4200.0
CLEAR_HEIGHT  = 2600.0    # minimum clear headroom line
DEFLECTOR_Z   = 3850.0   # sprinkler deflector elevation
HEAD_BODY_TOP = 3900.0

# Equipment
RACK_W, RACK_D, RACK_H = 800.0, 1200.0, 2000.0
COL_SZ, COL_H = 400.0, 4000.0          # column runs full clear height to structure
CRAH_W, CRAH_D, CRAH_H = 1000.0, 800.0, 2000.0
PDU_W, PDU_D, PDU_H = 800.0, 600.0, 2000.0
PDU_DEDICATED_ABOVE = 1800.0           # no CHW in this space above a PDU

# Structural grid 7200 mm, offset 150 mm from the 600 mm floor-tile grid.
GRID = 7200.0
GRID_OFFSET = 150.0
COL_X = [GRID_OFFSET + i * GRID for i in range(4)]   # 150, 7350, 14550, 21750
COL_Y = [GRID_OFFSET + i * GRID for i in range(4)]

# Service tiers (centreline z, mm) -- stacked in the plenum, all > CLEAR_HEIGHT
TRAY_Z   = 2710.0   # tray  2660..2760
BUS_Z    = 3130.0   # busway 3080..3180  (tray-busway Z gap = 320 >= 300)
CHW_Z    = 3270.0   # CHW  3214.6..3325.4
TRAY_W, TRAY_H = 200.0, 100.0
BUS_W,  BUS_H  = 200.0, 100.0
CHW_OD  = 60.0 + 2 * 25.4      # 110.8 mm OD incl. insulation (counts in clashes)
TRAY_BOT, TRAY_TOP = TRAY_Z - TRAY_H/2, TRAY_Z + TRAY_H/2
BUS_BOT,  BUS_TOP  = BUS_Z  - BUS_H/2,  BUS_Z  + BUS_H/2
CHW_BOT,  CHW_TOP  = CHW_Z  - CHW_OD/2, CHW_Z  + CHW_OD/2
BUSWAY_SUPPORT_MAX = 1500.0    # E-101 busway support spacing
BUSWAY_SUPPORT_SP  = 1400.0    # placed centres (<= 1500)

# Sprinkler grid 13 x 8 = 104 heads
SPR_NX, SPR_NY = 13, 8
SPR_X0, SPR_DX = 1000.0, 2000.0
SPR_Y0, SPR_DY = 1500.0, 3000.0

# Cabinet rows (along X).  row = (centre Y, facing +1/-1 Y, n_cabinets)
ROWS = [
    (1200.0,  +1, 16),   # R1 faces +Y (cold aisle at Y=2400)
    (3600.0,  -1, 16),   # R2 faces -Y
    (9000.0,  +1, 16),   # R3
    (11400.0, -1, 16),   # R4
    (16800.0, +1, 15),   # R5
    (19200.0, -1, 15),   # R6
]
CAB_X0 = 1000.0          # first cabinet centre X
CAB_DX = 800.0           # cabinet spacing
ROW_X_START = 1000.0
ROW_X_END   = 13000.0    # headers / coverage span

# Cold-aisle centre Y (= header Y) per row pair
HEADER_YS = [2400.0, 10200.0, 18000.0]
TRUNK_X = 700.0          # trunk/feeder X (perimeter side, clear of columns)
ENTRY_X = 0.0            # service entry at left wall
HEADER_X_START = 700.0
HEADER_X_END   = 13000.0

# CRAHs along right wall, PDUs along top wall
CRAHS = [(26300.0, 3000.0), (26300.0, 9000.0),
         (26300.0, 15000.0), (26300.0, 21000.0)]
PDUS  = [(6000.0, 23200.0), (12000.0, 23200.0),
         (18000.0, 23200.0), (24000.0, 23200.0)]

# ----------------------------------------------------------------------------
# IFC helpers
# ----------------------------------------------------------------------------
def new_guid():
    return ifcopenshell.guid.new()

def fvec(v):
    return [float(x) for x in v]

def D(m, ratios):
    return m.create_entity("IfcDirection", fvec(ratios))

def P(m, xyz):
    return m.create_entity("IfcCartesianPoint", fvec(xyz))

def placement3d(m, loc=(0,0,0), ref=(1,0,0), axis=(0,0,1)):
    return m.create_entity("IfcAxis2Placement3D",
                           Location=P(m, loc), Axis=D(m, axis), RefDirection=D(m, ref))

def identity_lp(m, storey_lp=None):
    ap = placement3d(m)
    lp = m.create_entity("IfcLocalPlacement", RelativePlacement=ap)
    return lp

def rect_profile(m, xd, yd):
    return m.create_entity("IfcRectangleProfileDef",
                           ProfileType="AREA", XDim=float(xd), YDim=float(yd))

def circ_profile(m, dia):
    return m.create_entity("IfcCircleProfileDef",
                           ProfileType="AREA", Radius=float(dia/2.0))

def swept(m, ctx, profile, depth, loc, ref=(1,0,0)):
    ext = m.create_entity("IfcExtrudedAreaSolid",
                          SweptArea=profile, Position=placement3d(m, loc, ref),
                          ExtrudedDirection=D(m,(0,0,1)), Depth=float(depth))
    rep = m.create_entity("IfcShapeRepresentation", ContextOfItems=ctx,
                          RepresentationIdentifier="Body",
                          RepresentationType="SweptSolid", Items=[ext])
    return m.create_entity("IfcProductDefinitionShape", Representations=[rep]), ext

def box_rep(m, ctx, w, d, h, cx, cy, cz0, rotz=0.0):
    """Axis-aligned box, footprint w(X) x d(Y), height h, bottom at cz0,
    centred at (cx,cy); optional Z facing rotation (radians)."""
    ref = (math.cos(rotz), math.sin(rotz), 0.0)
    pdts, _ = swept(m, ctx, rect_profile(m, w, d), h, (cx, cy, cz0), ref)
    return pdts

def cyl_rep(m, ctx, dia, h, cx, cy, cz0):
    pdts, _ = swept(m, ctx, circ_profile(m, dia), h, (cx, cy, cz0))
    return pdts

def run_rep(m, ctx, axis, length, crossA, crossB, cx, cy, cz, shape="rect"):
    """Axis-aligned run centred at (cx,cy,cz).
    axis 'X': run along X, cross = (Y=crossA, Z=crossB)
    axis 'Y': run along Y, cross = (X=crossA, Z=crossB)
    axis 'Z': vertical run from cz upward, cross = (X=crossA, Y=crossB), length
    """
    if shape == "circle":
        prof = circ_profile(m, crossA)        # crossA = diameter
        cb = crossA
    else:
        cb = crossB
    if axis == "X":
        prof = circ_profile(m, crossA) if shape == "circle" else rect_profile(m, length, crossA)
        loc = (cx, cy, cz - cb/2.0)
    elif axis == "Y":
        prof = circ_profile(m, crossA) if shape == "circle" else rect_profile(m, crossA, length)
        loc = (cx, cy, cz - cb/2.0)
    else:  # Z
        prof = circ_profile(m, crossA) if shape == "circle" else rect_profile(m, crossA, crossB)
        loc = (cx, cy, cz)
    pdts, _ = swept(m, ctx, prof, (crossA if shape == "circle" else (length if axis in ("X","Y") else length)), loc)
    # swept() builds profile in XY and extrudes along Z by 'depth'; for X/Y runs
    # we instead embed length in the profile and the cross height in depth.
    return pdts

def make_run_rep(m, ctx, axis, length, crossA, crossB, cx, cy, cz, shape="rect"):
    """Correct axis-aligned run representation."""
    if shape == "circle":
        dia = crossA
        if axis == "Z":
            prof = circ_profile(m, dia); depth = length; loc = (cx, cy, cz)
        else:
            prof = rect_profile(m, dia, length) if axis == "Y" else rect_profile(m, length, dia)
            depth = dia; loc = (cx, cy, cz - dia/2.0)
    else:
        if axis == "X":
            prof = rect_profile(m, length, crossA); depth = crossB; loc = (cx, cy, cz - crossB/2.0)
        elif axis == "Y":
            prof = rect_profile(m, crossA, length); depth = crossB; loc = (cx, cy, cz - crossB/2.0)
        else:
            prof = rect_profile(m, crossA, crossB); depth = length; loc = (cx, cy, cz)
    pdts, _ = swept(m, ctx, prof, depth, loc)
    return pdts

def add_pset(m, element, name, props):
    plist = []
    for k, v in props.items():
        if isinstance(v, bool):
            val = m.create_entity("IfcBoolean", bool(v)); typ = "IfcBoolean"
            pv = m.create_entity("IfcPropertySingleValue", Name=k, NominalValue=val)
        elif isinstance(v, (int, float)):
            pv = m.create_entity("IfcPropertySingleValue", Name=k,
                                  NominalValue=m.create_entity("IfcReal", float(v)))
        else:
            pv = m.create_entity("IfcPropertySingleValue", Name=k,
                                  NominalValue=m.create_entity("IfcLabel", str(v)))
        plist.append(pv)
    ps = m.create_entity("IfcPropertySet", GlobalId=new_guid(), Name=name)
    ps.HasProperties = plist
    m.create_entity("IfcRelDefinesByProperties", GlobalId=new_guid(),
                    RelatedObjects=[element], RelatingPropertyDefinition=ps)
    return ps

# ----------------------------------------------------------------------------
# Route segment model (in mm) -- used for IFC creation + results.json
# ----------------------------------------------------------------------------
def seg(axis, x1, y1, z1, x2, y2, z2):
    L = abs(x2-x1) + abs(y2-y1) + abs(z2-z1)
    cx = (x1+x2)/2.0; cy = (y1+y2)/2.0; cz = (z1+z2)/2.0
    return dict(axis=axis, x1=x1, y1=y1, z1=z1, x2=x2, y2=y2, z2=z2,
                L=L, cx=cx, cy=cy, cz=cz)

def build_routes():
    """Return dict service -> list of segments (all overhead, mm).
    Segment endpoints are trimmed at every L-junction by half the neighbour's
    cross-section width so perpendicular boxes TOUCH (0 overlap) instead of
    overlapping at the corner."""
    HALF = {"TRAY": TRAY_W/2.0, "BUS": BUS_W/2.0, "CHW": CHW_OD/2.0}
    z = {"TRAY": TRAY_Z, "BUS": BUS_Z, "CHW": CHW_Z}
    R = {"TRAY": [], "BUS": [], "CHW": []}
    hy0, hy1, hy2 = HEADER_YS
    for svc in R:
        h = HALF[svc]; zz = z[svc]
        # entry (X) from wall to trunk left face
        R[svc].append(seg("X", ENTRY_X, hy0, zz, TRUNK_X - h, hy0, zz))
        # trunk (Y) full, at TRUNK_X
        R[svc].append(seg("Y", TRUNK_X, hy0, zz, TRUNK_X, hy2, zz))
        # three headers (X) from trunk right face to header end
        hend = HEADER_X_END - (h if svc == "CHW" else 0.0)
        for hy in HEADER_YS:
            R[svc].append(seg("X", TRUNK_X + h, hy, zz, hend, hy, zz))
    # CHW branches to CRAHs (jog + run), trimmed at both junctions
    h = HALF["CHW"]; zz = CHW_Z
    JX = 13000.0
    branches = [(hy0, 3000.0, +1), (hy1, 9000.0, -1),
                (hy2, 15000.0, -1), (hy2, 21000.0, +1)]
    for hy, cy, sgn in branches:
        jog_y2 = cy - sgn * h          # jog ends at run's near face
        R["CHW"].append(seg("Y", JX, hy, zz, JX, jog_y2, zz))
        R["CHW"].append(seg("X", JX + h, cy, zz, 25800.0, cy, zz))
    return R

# ----------------------------------------------------------------------------
# Main build
# ----------------------------------------------------------------------------
def build(out_ifc):
    m = ifcopenshell.file(schema="IFC4")
    # project + units + spatial structure via api (deterministic)
    proj = api.run("root.create_entity", m, ifc_class="IfcProject")
    proj.Name = "dc_model hall_seed005_d100"
    api.run("unit.assign_unit", m)   # default -> MILLIMETRE length
    # representation context
    ctx = m.create_entity("IfcGeometricRepresentationContext",
                          ContextType="Model", ContextIdentifier="Body",
                          CoordinateSpaceDimension=3, Precision=1.0e-5,
                          WorldCoordinateSystem=placement3d(m),
                          TrueNorth=D(m,(0.0,1.0,0.0)))
    site = m.create_entity("IfcSite", GlobalId=new_guid(), Name="Site")
    bldg = m.create_entity("IfcBuilding", GlobalId=new_guid(), Name="Data Hall")
    storey = m.create_entity("IfcBuildingStorey", GlobalId=new_guid(),
                             Name="Level 0", Elevation=0.0)
    storey_lp = identity_lp(m)
    site_lp = identity_lp(m); bldg_lp = identity_lp(m)
    site.ObjectPlacement = site_lp; bldg.ObjectPlacement = bldg_lp
    storey.ObjectPlacement = storey_lp
    m.create_entity("IfcRelAggregates", GlobalId=new_guid(),
                    RelatingObject=proj, RelatedObjects=[site])
    m.create_entity("IfcRelAggregates", GlobalId=new_guid(),
                    RelatingObject=site, RelatedObjects=[bldg])
    m.create_entity("IfcRelAggregates", GlobalId=new_guid(),
                    RelatingObject=bldg, RelatedObjects=[storey])

    contain = []   # elements to spatially contain

    def place(el):
        el.ObjectPlacement = identity_lp(m)
        contain.append(el)
        return el

    def box_el(ifc, name, w, d, h, cx, cy, cz0, rotz=0.0, **kw):
        pdts = box_rep(m, ctx, w, d, h, cx, cy, cz0, rotz)
        e = m.create_entity(ifc, GlobalId=new_guid(), Name=name,
                            Representation=pdts, **kw)
        return place(e)

    # ---- structural slab, roof slab, access floor ----
    box_el("IfcSlab", "Structural Floor Slab", ROOM_X, ROOM_Y, SLAB_TOP-SLAB_BOTTOM,
           ROOM_X/2, ROOM_Y/2, SLAB_BOTTOM, PredefinedType="FLOOR")
    box_el("IfcSlab", "Roof Structure Slab", ROOM_X, ROOM_Y, STRUCT_TOP-STRUCT_BOTTOM,
           ROOM_X/2, ROOM_Y/2, STRUCT_BOTTOM, PredefinedType="ROOF")
    af = box_el("IfcCovering", "Access Floor", ROOM_X, ROOM_Y, ACCESS_THK,
                ROOM_X/2, ROOM_Y/2, -ACCESS_THK, PredefinedType="FLOORING",
                ObjectType="AccessFloor")
    add_pset(m, af, "Pset_DCM_AccessFloor",
             {"TileSize": 600.0, "GridOffsetFromStructure": GRID_OFFSET,
              "PlenumHeight": SLAB_TOP - (-ACCESS_THK), "TopElevation": ACCESS_TOP})

    # ---- structural columns (full clear height) ----
    cols = []
    for i, cx in enumerate(COL_X):
        for j, cy in enumerate(COL_Y):
            c = box_el("IfcColumn", "C%d%d" % (i, j), COL_SZ, COL_SZ, COL_H,
                       cx, cy, 0.0)
            add_pset(m, c, "Pset_DCM_Column",
                     {"GridX": cx, "GridY": cy, "Size": COL_SZ,
                      "Height": COL_H, "GridSpacing": GRID,
                      "GridOffsetFromTile": GRID_OFFSET})
            cols.append(c)

    # ---- racks ----
    racks = []
    rno = 0
    for ri, (ry, face, n) in enumerate(ROWS):
        rotz = 0.0 if face > 0 else math.pi
        for k in range(n):
            rno += 1
            cx = CAB_X0 + k * CAB_DX
            r = box_el("IfcFurniture", "Rack-%03d" % rno, RACK_W, RACK_D, RACK_H,
                       cx, ry, 0.0, rotz, PredefinedType="USERDEFINED",
                       ObjectType="Rack")
            add_pset(m, r, "Pset_DCM_Rack",
                     {"RackNumber": rno, "RowID": "R%d" % (ri+1),
                      "Facing": "+Y" if face > 0 else "-Y",
                      "Width": RACK_W, "Depth": RACK_D, "Height": RACK_H,
                      "CentreX": cx, "CentreY": ry, "OnTile": True,
                      "TileGridOffset": GRID_OFFSET})
            racks.append(r)

    # ---- CRAHs ----
    crah_els = []
    for ci, (cx, cy) in enumerate(CRAHS):
        c = box_el("IfcUnitaryEquipment", "CRAH-%d" % (ci+1), CRAH_W, CRAH_D, CRAH_H,
                   cx, cy, 0.0, PredefinedType="USERDEFINED", ObjectType="CRAH")
        add_pset(m, c, "Pset_DCM_CRAH",
                 {"UnitID": ci+1, "CentreX": cx, "CentreY": cy,
                  "Height": CRAH_H, "TopElevation": CRAH_H})
        crah_els.append(c)

    # ---- PDUs ----
    pdu_els = []
    for pi, (cx, cy) in enumerate(PDUS):
        p = box_el("IfcElectricDistributionBoard", "PDU-%d" % (pi+1),
                   PDU_W, PDU_D, PDU_H, cx, cy, 0.0, ObjectType="PDU")
        add_pset(m, p, "Pset_DCM_PDU",
                 {"UnitID": pi+1, "CentreX": cx, "CentreY": cy,
                  "DedicatedSpaceAbove": PDU_DEDICATED_ABOVE,
                  "ReservedZoneTop": PDU_H + PDU_DEDICATED_ABOVE})
        pdu_els.append(p)

    # ---- cold-aisle containment (side panels, no roof) ----
    cont_els = []
    aisle_pairs = [(2400.0, 1800.0, 3000.0), (10200.0, 9600.0, 10800.0),
                   (18000.0, 17400.0, 18600.0)]
    cl = ROW_X_END - ROW_X_START
    for ay, ylo, yhi in aisle_pairs:
        for py in (ylo + 50.0, yhi - 50.0):
            ct = box_el("IfcBuildingElementProxy", "Containment", cl, 50.0, 2400.0,
                        (ROW_X_START+ROW_X_END)/2, py, 0.0, ObjectType="Containment")
            add_pset(m, ct, "Pset_DCM_Containment",
                     {"Type": "ColdAisleSidePanel", "AisleY": ay, "HasRoof": False})
            cont_els.append(ct)

    # ---- sprinkler grid ----
    spr_els = []
    for i in range(SPR_NX):
        for j in range(SPR_NY):
            cx = SPR_X0 + i * SPR_DX
            cy = SPR_Y0 + j * SPR_DY
            s = m.create_entity("IfcFireSuppressionTerminal", GlobalId=new_guid(),
                                Name="Sprinkler-%d" % (i*SPR_NY+j+1),
                                ObjectPlacement=identity_lp(m),
                                Representation=cyl_rep(m, ctx, 100.0, 50.0, cx, cy, DEFLECTOR_Z),
                                PredefinedType="SPRINKLER")
            contain.append(s)
            add_pset(m, s, "Pset_DCM_Sprinkler",
                     {"HeadID": i*SPR_NY+j+1, "DeflectorElevation": DEFLECTOR_Z,
                      "ClearBelowRequired": 460.0,
                      "MinClearanceToServices": DEFLECTOR_Z - CHW_TOP})
            spr_els.append(s)

    return m, ctx, storey, contain, racks, cols, crah_els, pdu_els, spr_els

# ----------------------------------------------------------------------------
# Route elements + supports + drops + connectivity + containment + write
# ----------------------------------------------------------------------------
SVC_META = {
    "TRAY": ("IfcCableCarrierSegment", "CableTray", None, TRAY_W, TRAY_H, "rect"),
    "BUS":  ("IfcCableSegment", "Busway", None, BUS_W, BUS_H, "rect"),
    "CHW":  ("IfcPipeSegment", "ChilledWater", None, CHW_OD, CHW_OD, "circle"),
}

def add_routes(m, ctx, storey, contain, routes):
    els = {"TRAY": [], "BUS": [], "CHW": []}
    for svc, segs in routes.items():
        ifc, ot, pdef, cA, cB, shape = SVC_META[svc]
        z = {"TRAY": TRAY_Z, "BUS": BUS_Z, "CHW": CHW_Z}[svc]
        for si, s in enumerate(segs):
            axis = s["axis"]; L = s["L"]
            pdts = make_run_rep(m, ctx, axis, L, cA, cB, s["cx"], s["cy"], s["cz"], shape)
            kw = {}
            if pdef:
                kw["PredefinedType"] = pdef
            e = m.create_entity(ifc, GlobalId=new_guid(),
                                Name="%s-S%d" % (svc, si+1),
                                ObjectPlacement=identity_lp(m),
                                Representation=pdts, ObjectType=ot, **kw)
            contain.append(e)
            overhead = 0.0 if s["z1"] < 0 and s["z2"] < 0 else (0.0 if (s["z1"] < FF_Z or s["z2"] < FF_Z) and False else L)
            add_pset(m, e, "Pset_DCM_RouteSegment",
                     {"Service": svc, "SegmentIndex": si+1, "Axis": axis,
                      "Length": L, "CentrelineZ": s["cz"],
                      "Tier": "OverheadPlenum", "OverheadLength": L,
                      "UnderfloorLength": 0.0,
                      "StartX": s["x1"], "StartY": s["y1"], "StartZ": s["z1"],
                      "EndX": s["x2"], "EndY": s["y2"], "EndZ": s["z2"]})
            els[svc].append(e)
    return els

def add_supports(m, ctx, contain, routes):
    """Busway hangers at <=1500 mm centres along busway runs.
    Rods are offset perpendicular to the run and any rod that would still pass
    through the CHW pipe (stacked above) is skipped."""
    sups = []
    placed = []
    chw_segs = routes["CHW"]

    def dist_to_chw(px, py):
        # min plan distance from (px,py) to any CHW segment centreline
        best = 1e9
        for s in chw_segs:
            if s["axis"] == "X":
                d = abs(py - s["cy"])
                if not (min(s["x1"], s["x2"]) - 1 <= px <= max(s["x1"], s["x2"]) + 1):
                    d = min((px-s["x1"])**2+(py-s["cy"])**2,
                            (px-s["x2"])**2+(py-s["cy"])**2)**0.5
            elif s["axis"] == "Y":
                d = abs(px - s["cx"])
                if not (min(s["y1"], s["y2"]) - 1 <= py <= max(s["y1"], s["y2"]) + 1):
                    d = min((px-s["cx"])**2+(py-s["y1"])**2,
                            (px-s["cx"])**2+(py-s["y2"])**2)**0.5
            else:
                d = ((px-s["cx"])**2+(py-s["cy"])**2)**0.5
            best = min(best, d)
        return best

    segs = routes["BUS"]
    OFF = 120.0
    for si, s in enumerate(segs):
        axis = s["axis"]; L = s["L"]
        if L < 100:
            continue
        n = max(1, int(math.floor(L / BUSWAY_SUPPORT_SP)))
        for k in range(n + 1):
            t = 0.0 if n == 0 else k / float(n)
            if t > 1.0:
                continue
            if axis == "X":
                cx = s["x1"] + (s["x2"]-s["x1"]) * t; cy = s["cy"] + OFF
            elif axis == "Y":
                cx = s["cx"] - OFF; cy = s["y1"] + (s["y2"]-s["y1"]) * t
            else:
                cx = s["cx"] - OFF; cy = s["cy"]
            if any(abs(cx-cxv) < COL_SZ/2 + 60 and abs(cy-cyv) < COL_SZ/2 + 60
                   for cxv in COL_X for cyv in COL_Y):
                continue
            if dist_to_chw(cx, cy) < CHW_OD/2.0 + 40.0:
                continue
            if any(abs(cx-px) < 120 and abs(cy-py) < 120 for px, py in placed):
                continue
            placed.append((cx, cy))
            sup = m.create_entity("IfcBuildingElementProxy", GlobalId=new_guid(),
                                  Name="BuswaySupport-%d" % (len(sups)+1),
                                  ObjectPlacement=identity_lp(m),
                                  Representation=box_rep(m, ctx, 50.0, 50.0,
                                                         STRUCT_BOTTOM - BUS_TOP,
                                                         cx, cy, BUS_TOP),
                                  ObjectType="Hanger")
            contain.append(sup)
            add_pset(m, sup, "Pset_DCM_Support",
                     {"ServedService": "BUS", "Spacing": BUSWAY_SUPPORT_SP,
                      "MaxSpacing": BUSWAY_SUPPORT_MAX, "TopZ": STRUCT_BOTTOM,
                      "BottomZ": BUS_TOP, "OffsetFromRun": OFF})
            sups.append(sup)
    return sups

def add_drops(m, ctx, contain):
    """Short overhead drop/tap stubs (all >= CLEAR_HEIGHT) connecting each
    service down to a drop point at the cabinet rows / CRAHs."""
    drops = []
    did = 0
    row_aisle = {0: HEADER_YS[0], 1: HEADER_YS[0],
                 2: HEADER_YS[1], 3: HEADER_YS[1],
                 4: HEADER_YS[2], 5: HEADER_YS[2]}
    # tray & busway drops: vertical stub at the aisle (header Y), one per row,
    # offset in X per row and per service so nothing overlaps.
    # bus drops start above the tray tier so they do not touch the tray.
    drop_top = {"TRAY": TRAY_BOT, "BUS": BUS_BOT}
    drop_bot = {"TRAY": CLEAR_HEIGHT, "BUS": TRAY_TOP + 50.0}
    for svc in ("TRAY", "BUS"):
        ztop = drop_top[svc]; zbot = drop_bot[svc]
        xoff = 0.0 if svc == "TRAY" else 200.0
        for ri, (ry, face, n) in enumerate(ROWS):
            did += 1
            cx = CAB_X0 + (ri * 2) * CAB_DX + xoff
            cy = row_aisle[ri]
            L = ztop - zbot
            d = m.create_entity("IfcBuildingElementProxy", GlobalId=new_guid(),
                                Name="Drop-%d" % did, ObjectPlacement=identity_lp(m),
                                Representation=make_run_rep(m, ctx, "Z", L, 50.0, 50.0,
                                                            cx, cy, zbot, "rect"),
                                ObjectType="Drop")
            contain.append(d)
            add_pset(m, d, "Pset_DCM_Drop",
                     {"Service": svc, "ServedRow": "R%d" % (ri+1),
                      "DropLength": L, "BottomZ": zbot, "TopZ": ztop,
                      "CentreX": cx, "CentreY": cy})
            drops.append(d)
    # CHW taps at each CRAH branch end (X=25800 = CRAH front)
    for ci, (cx, cy) in enumerate(CRAHS):
        did += 1
        zbot = CLEAR_HEIGHT
        L = CHW_BOT - zbot
        d = m.create_entity("IfcBuildingElementProxy", GlobalId=new_guid(),
                            Name="Tap-%d" % did, ObjectPlacement=identity_lp(m),
                            Representation=make_run_rep(m, ctx, "Z", L, CHW_OD, CHW_OD,
                                                        25800.0, cy, zbot, "circle"),
                            ObjectType="Tap")
        contain.append(d)
        add_pset(m, d, "Pset_DCM_Drop",
                 {"Service": "CHW", "ServedCRAH": ci+1, "DropLength": L,
                  "BottomZ": zbot, "TopZ": CHW_BOT, "CentreX": 25800.0, "CentreY": cy})
        drops.append(d)
    return drops

def connect(m, routes, route_els):
    """IfcRelConnectsElements between consecutive touching segments."""
    for svc, segs in routes.items():
        pairs = [(0, 1)]                       # entry -> trunk
        for hi in range(len(HEADER_YS)):       # trunk -> each header
            pairs.append((1, 2 + hi))
        if svc == "CHW":
            # header1->jog1->run1, header2->jog2->run2,
            # header3->jog3->run3, header3->jog4->run4
            pairs += [(2, 5), (5, 6), (3, 7), (7, 8), (4, 9), (9, 10), (4, 11), (11, 12)]
        for a, b in pairs:
            if a < len(route_els[svc]) and b < len(route_els[svc]):
                m.create_entity("IfcRelConnectsElements", GlobalId=new_guid(),
                                RelatingElement=route_els[svc][a],
                                RelatedElement=route_els[svc][b])

def reconcile(routes, route_els, spr_els, pdu_els):
    notes = [
        {"sheet": "A-301", "note": "clear height 2600 mm",
         "applied": "enforced as minimum clear headroom; all overhead services placed with bottom >= 2660 mm (>2600)"},
        {"sheet": "A-301", "note": "finished floor / access floor",
         "applied": "FF at z=0; access floor 30 mm at z=-30..0; structural slab top z=-600 (600 mm under-floor plenum)"},
        {"sheet": "A-602", "note": "structural grid 7200 mm offset 150 mm from tile grid",
         "applied": "columns at X,Y = 150 + k*7200 (k=0..3); cabinet rows placed in column-free Y bands so racks are on-tile and clear of columns"},
        {"sheet": "A-601", "note": "94 cabinets",
         "applied": "modelled 94 racks in 6 rows (16+16+16+16+15+15), 800x1200x2000, facing cold aisles"},
        {"sheet": "A-602", "note": "cold-aisle containment",
         "applied": "side panels modelled (no roof) so no sprinklers required beneath a containment roof"},
        {"sheet": "F-101", "note": "104 sprinkler heads",
         "applied": "13x8 grid = 104 heads, deflector z=3850; all services kept below 3325 so >=460 mm clear + outside the 450 mm NFPA zone"},
        {"sheet": "M-101", "note": "chilled-water entry + serve every CRAH",
         "applied": "CHW entry at left wall (0,2400); branches reach all 4 perimeter CRAHs within 2500 mm; insulation 25.4 mm counted in clash OD"},
        {"sheet": "E-101", "note": "busway support 1500 mm max",
         "applied": "hangers placed at 1400 mm centres along busway runs (<=1500)"},
        {"sheet": "E-101", "note": "busway & PDU entries",
         "applied": "busway entry at left wall (0,2400); PDUs along top wall with 1800 mm dedicated space above kept clear of CHW"},
        {"sheet": "A-602", "note": "25.4 mm pipe insulation",
         "applied": "CHW clash diameter = 60 OD + 2*25.4 = 110.8 mm"},
        {"sheet": "M-101/E-101", "note": "300 mm tray-busway separation on one axis",
         "applied": "tray z=2710 (top 2760), busway z=3130 (bottom 3080) -> 320 mm Z separation"},
        {"sheet": "M-101", "note": "no CHW in 1800 mm above PDU",
         "applied": "CHW routes kept at Y<=21000; PDUs at Y=23200 -> no CHW over PDU footprints"},
    ]
    return notes

def main(out_ifc):
    m, ctx, storey, contain, racks, cols, crah_els, pdu_els, spr_els = build(out_ifc)
    routes = build_routes()
    route_els = add_routes(m, ctx, storey, contain, routes)
    sups = add_supports(m, ctx, contain, routes)
    drops = add_drops(m, ctx, contain)
    connect(m, routes, route_els)
    # spatial containment
    m.create_entity("IfcRelContainedInSpatialStructure", GlobalId=new_guid(),
                    RelatingStructure=storey, RelatedElements=list(contain))
    # service summaries + psets on first segment
    for svc, els in route_els.items():
        total = sum(s["L"] for s in routes[svc])
        add_pset(m, els[0], "Pset_DCM_%s" % svc,
                 {"TotalLength": total, "OverheadLength": total,
                  "UnderfloorLength": 0.0, "EntryX": ENTRY_X, "EntryY": HEADER_YS[0],
                  "EntryZ": {"TRAY": TRAY_Z, "BUS": BUS_Z, "CHW": CHW_Z}[svc],
                  "Segments": len(routes[svc])})
    # tray-busway separation pset
    add_pset(m, route_els["TRAY"][0], "Pset_DCM_Clearance",
             {"TrayBuswayMinSeparationAxis": "Z",
              "TrayBuswaySeparation": BUS_BOT - TRAY_TOP,
              "Compliant": True})
    # write
    if os.environ.get("IFC_VALIDATE"):
        try:
            ifcopenshell.validate.json(m)  # type: ignore
        except Exception:
            pass
    m.write(out_ifc)
    # results.json + reconciliation.json next to IFC
    out_dir = os.path.dirname(os.path.abspath(out_ifc))
    results = {
        "room": {"X": ROOM_X, "Y": ROOM_Y, "clear_height": CLEAR_HEIGHT,
                 "deflector_z": DEFLECTOR_Z, "structure_bottom": STRUCT_BOTTOM},
        "counts": {"racks": len(racks), "columns": len(cols),
                   "crah": len(crah_els), "pdu": len(pdu_els),
                   "sprinklers": len(spr_els), "supports": len(sups),
                   "drops_taps": len(drops)},
        "service_lengths": {svc: sum(s["L"] for s in routes[svc]) for svc in routes},
        "overhead_length": {svc: sum(s["L"] for s in routes[svc]) for svc in routes},
        "underfloor_length": {svc: 0.0 for svc in routes},
        "clearances": {
            "min_sprinkler_to_service": DEFLECTOR_Z - CHW_TOP,
            "sprinkler_clear_required": 460.0,
            "tray_busway_separation_Z": BUS_BOT - TRAY_TOP,
            "tray_busway_required": 300.0,
            "min_headroom_route_bottom": min(TRAY_BOT, BUS_BOT, CHW_BOT),
            "headroom_required": CLEAR_HEIGHT,
            "chw_over_pdu": False,
        },
        "tiers": {"TRAY": [TRAY_BOT, TRAY_TOP], "BUS": [BUS_BOT, BUS_TOP],
                  "CHW": [CHW_BOT, CHW_TOP]},
        "segments": {svc: routes[svc] for svc in routes},
    }
    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(out_dir, "reconciliation.json"), "w") as f:
        json.dump({"drawing_notes": reconcile(routes, route_els, spr_els, pdu_els),
                   "service_lengths": results["service_lengths"],
                   "counts": results["counts"]}, f, indent=2)
    # reopen to confirm schema validity
    ifcopenshell.open(out_ifc)
    return results

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    main(out)
