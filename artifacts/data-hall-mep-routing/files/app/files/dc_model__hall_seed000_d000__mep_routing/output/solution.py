#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Data-hall overhead MEP coordination model (dc_model hall_seed000_d000).
Self-contained IFC4 builder. All dimensions read off the 7-sheet drawing set are
baked in as literals (no PNG read-back at runtime). Writes one IFC4 file to
sys.argv[1] (default output/model.ifc).

Engineering quantities are computed deterministically and written to
output/results.json and output/reconciliation.json alongside the IFC.
"""
import sys, os, json, math

import ifcopenshell
from ifcopenshell import validate

# ----------------------------------------------------------------------------
# DRAWING-SET LITERALS (read off A-101/A-301/A-601/A-602/M-101/E-101/F-101)
# ----------------------------------------------------------------------------
# Room: ~27 m x 21 m (from A-101 overall dims). 128 cabinets (A-601 schedule).
ROOM_X = 27000.0      # mm, interior length  (X)
ROOM_Y = 21000.0      # mm, interior depth  (Y)
WALL_T = 200.0        # mm wall thickness (perimeter)

# Raised access floor (A-602): 600 mm module, 600 mm plenum height
AFF_HEIGHT = 600.0    # access-floor panel thickness + pedestal plenum (below FF)
FF_Z = 0.0            # finished floor (top of access floor) = z=0 datum
SLAB_SOFFIT = 4500.0  # structural slab soffit (ceiling) above FF
CLEAR_HEIGHT = 4500.0 # clear height floor-to-soffit

# Cabinets (A-601): 600 x 1200 x 2000 mm, 128 ea
CAB_W = 600.0
CAB_D = 1200.0
CAB_H = 2000.0
N_ROWS = 4
N_CAB_PER_ROW = 32     # 4 x 32 = 128
# Cabinet run spans X 3900..23100 (centered on 27000 length, 3900 end-zones)
CAB_X0 = 3900.0
CAB_X1 = CAB_X0 + N_CAB_PER_ROW * CAB_W      # 23100
# Row Y centre/face geometry: rows occupy Y 4500..16500, 3 cold aisles between
ROW_YF = [4500.0, 8100.0, 11700.0, 15300.0]  # row near (low-Y) faces
ROW_YC = [5100.0, 8700.0, 12300.0, 15900.0]  # row centre-lines
AISLE_YC = [6900.0, 10500.0, 14100.0]        # cold-aisle centre-lines
AISLE_W = 2400.0                              # cold-aisle width (rows 1200 + aisle 2400 -> 4x1200+3x2400=12000)
# containment roof over each cold aisle at ceiling level
CONTAIN_Z = 3900.0

# Elevation tiers (mm above FF) -- overhead plenum band 2600 headroom .. 3390 sprinkler
# tray (telecom) lowest, busway mid, CHW pipe highest
TRAY_Z = 2700.0          # centreline
TRAY_H = 100.0           # tray depth
TRAY_W = 600.0           # tray width (per A-602 cable tray)
BUSWAY_Z = 3100.0        # centreline
BUSWAY_H = 100.0
BUSWAY_W = 100.0
CHW_Z = 3300.0           # centreline
CHW_OD = 89.0            # pipe OD mm (per M-101)
CHW_INS = 25.4           # insulation thickness (NFPA / spec)
CHW_RO = CHW_OD/2.0 + CHW_INS   # effective outer radius incl insulation
# derived vertical gaps
TRAY_TOP = TRAY_Z + TRAY_H/2.0       # 2750
BUSWAY_BOT = BUSWAY_Z - BUSWAY_H/2.0 # 3050  -> tray-busway sep = 300 (Z axis)
CHW_BOT = CHW_Z - CHW_RO             # 3300 - 70.45 = 3229.55
CHW_TOP = CHW_Z + CHW_RO             # 3370.45
# sprinkler deflector + NFPA 13 clearances
DEFLECTOR_Z = 3850.0
CLEAR_BELOW_DEFLECTOR = 460.0
DEFLECTOR_CLEAR_Z = DEFLECTOR_Z - CLEAR_BELOW_DEFLECTOR  # 3390
NFPA_OBSTR = 450.0
MIN_HEADROOM = 2600.0
# service entries on right wall (E-101 busway entry, M-101 CHW entry, tray entry)
# entries stop 10 mm short of the east wall inner face (clash-free wall sleeve)
ENTRY_X = ROOM_X - WALL_T - 10.0      # 26790
TRAY_ENTRY_Y = AISLE_YC[0]   # 6900
BUSWAY_ENTRY_Y = AISLE_YC[1] # 10500
CHW_ENTRY_Y = AISLE_YC[2]    # 14100
SPINE_X = 23500.0
TOOTH_X0 = CAB_X0            # 3900 (start of cabinet run)
TOOTH_X1 = SPINE_X           # teeth run to spine

# CRAH units (perimeter, A-101): 8 units, 4 top + 4 bottom
CRAH_W = 900.0
CRAH_D = 1200.0
CRAH_H = 2400.0
CRAH_TOP_Y = 19500.0
CRAH_BOT_Y = 1500.0
CRAH_XS = [8000.0, 14000.0, 20000.0, 24000.0]
CHW_TOP_HDR_Y = 18500.0
CHW_BOT_HDR_Y = 2500.0

# PDUs (E-101): 2 units fed by busway, 1800 mm dedicated CHW-exclusion above
PDU_W = 1200.0
PDU_D = 800.0
PDU_H = 2100.0
PDU1_C = (26000.0, 3000.0)
PDU2_C = (26000.0, 18700.0)

# Columns (A-301/A-101 structural grid): full clear height, 600x600.
# Two column lines (X=2000 left, X=25000 right) at Y values clear of all
# services, CRAHs, sprinklers and cabinet rows.
COL_S = 600.0
COL_H = SLAB_SOFFIT
COLS = [
    (2000.0, 2000.0),  (2000.0, 7500.0),  (2000.0, 13000.0), (2000.0, 17000.0),
    (25000.0, 2000.0),(25000.0, 7500.0), (25000.0, 13000.0),(25000.0, 17000.0),
]

# Sprinkler grid (F-101): regular ceiling grid, deflectors at DEFLECTOR_Z
SPK_XS = [1500.0 + 3000.0*i for i in range(9)]   # 1500..25500
SPK_YS = [1500.0 + 3000.0*j for j in range(7)]  # 1500..19500

# ----------------------------------------------------------------------------
# RESULTS / engineering computation
# ----------------------------------------------------------------------------
results = {}
results["room"] = {"x_mm": ROOM_X, "y_mm": ROOM_Y, "clear_height_mm": CLEAR_HEIGHT}
results["cabinets"] = {"count": N_ROWS*N_CAB_PER_ROW, "w": CAB_W, "d": CAB_D, "h": CAB_H}

# Route segment catalogue (axis-aligned). Each: (x1,y1,z1)->(x2,y2,z2), section
def seg_len(s):
    return abs(s[3]-s[0]) + abs(s[4]-s[1]) + abs(s[5]-s[2])

def tooth_runs(yc, z):
    # aisle run along X from TOOTH_X0 to SPINE_X at y=yc, z centreline
    return [(TOOTH_X0, yc, z, SPINE_X, yc, z)]
def spine_run(z):
    return [(SPINE_X, AISLE_YC[0], z, SPINE_X, AISLE_YC[-1], z)]
def entry_run(yc, z):
    return [(SPINE_X, yc, z, ENTRY_X, yc, z)]

tray_segs, busway_segs, chw_segs = [], [], []
for yc in AISLE_YC:
    tray_segs += tooth_runs(yc, TRAY_Z)
    busway_segs += tooth_runs(yc, BUSWAY_Z)
    chw_segs += tooth_runs(yc, CHW_Z)
tray_segs += spine_run(TRAY_Z) + [entry_run(TRAY_ENTRY_Y, TRAY_Z)[0]]
busway_segs += spine_run(BUSWAY_Z) + [entry_run(BUSWAY_ENTRY_Y, BUSWAY_Z)[0]]
chw_segs += spine_run(CHW_Z) + [(SPINE_X, CHW_ENTRY_Y, CHW_Z, ENTRY_X - CHW_RO - 2.0, CHW_ENTRY_Y, CHW_Z)]
# CHW perimeter reach to CRAHs (top + bottom headers + spine risers)
chw_segs += [(SPINE_X, AISLE_YC[-1], CHW_Z, SPINE_X, CHW_TOP_HDR_Y, CHW_Z)]   # riser up
chw_segs += [(24000.0, CHW_TOP_HDR_Y, CHW_Z, 8000.0, CHW_TOP_HDR_Y, CHW_Z)]   # top header
chw_segs += [(SPINE_X, AISLE_YC[0], CHW_Z, SPINE_X, CHW_BOT_HDR_Y, CHW_Z)]    # riser down
chw_segs += [(24000.0, CHW_BOT_HDR_Y, CHW_Z, 8000.0, CHW_BOT_HDR_Y, CHW_Z)]   # bottom header
# busway feeds to PDUs
busway_segs += [(SPINE_X, AISLE_YC[0], BUSWAY_Z, SPINE_X, 3000.0, BUSWAY_Z),
                (SPINE_X, 3000.0, BUSWAY_Z, 26000.0, 3000.0, BUSWAY_Z)]
busway_segs += [(SPINE_X, AISLE_YC[-1], BUSWAY_Z, SPINE_X, 18700.0, BUSWAY_Z),
                (SPINE_X, 18700.0, BUSWAY_Z, 26000.0, 18700.0, BUSWAY_Z)]

def total_len(segs):
    return sum(seg_len(s) for s in segs)
results["length_mm"] = {
    "tray_overhead": total_len(tray_segs),
    "busway_overhead": total_len(busway_segs),
    "chw_overhead": total_len(chw_segs),
    "total_overhead": total_len(tray_segs)+total_len(busway_segs)+total_len(chw_segs),
    "underfloor": 0.0,
}
results["elevations"] = {"tray_z": TRAY_Z, "busway_z": BUSWAY_Z, "chw_z": CHW_Z}
results["code"] = {
    "min_headroom_mm": MIN_HEADROOM, "achieved_headroom_mm": TRAY_Z - TRAY_H/2.0,
    "deflector_z": DEFLECTOR_Z, "clear_below_deflector_mm": CLEAR_BELOW_DEFLECTOR,
    "chw_top_mm": CHW_TOP, "deflector_clear_z_mm": DEFLECTOR_CLEAR_Z,
    "tray_busway_sep_mm": BUSWAY_BOT - TRAY_TOP,
    "chw_insulation_mm": CHW_INS,
}
results["clearances"] = {
    "sprinkler_to_chw_vertical_mm": DEFLECTOR_Z - CHW_TOP,
    "pdu1_chw_min_mm": 0.0, "pdu2_chw_min_mm": 0.0,
    "tray_busway_vertical_mm": BUSWAY_BOT - TRAY_TOP,
}

# clash box computation for self-check (used by verify_domain externally too)
def aabb_from_seg(s, w, h, od_ro=None):
    x1,y1,z1,x2,y2,z2 = s
    if od_ro is not None:  # pipe: square bbox from OD+ins radius
        r = od_ro
        return (min(x1,x2)-r, min(y1,y2)-r, z1-r, max(x1,x2)+r, max(y1,y2)+r, z2+r)
    # tray/busway: width across the run (perpendicular in plan), depth vertical
    if abs(x2-x1) > 0:   # runs along X -> width in Y
        return (min(x1,x2), min(y1,y2)-w/2, z1-h/2, max(x1,x2), max(y1,y2)+w/2, z1+h/2)
    else:                 # runs along Y -> width in X
        return (min(x1,x2)-w/2, min(y1,y2), z1-h/2, max(x1,x2)+w/2, max(y1,y2), z1+h/2)

# Save results for diagnostics
out_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else "output"

# ----------------------------------------------------------------------------
# IFC BUILD
# ----------------------------------------------------------------------------
def build(ifc_path):
    f = ifcopenshell.file(schema='IFC4')
    _gid = [0]
    def gid():
        _gid[0]+=1
        return ifcopenshell.guid.new()  # deterministic-ish; use guid module
    # units
    lenunit = f.create_entity("IfcSIUnit", UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE")
    areaunit = f.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE")
    volunit = f.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE")
    uctx = f.create_entity("IfcUnitAssignment", Units=[lenunit, areaunit, volunit])
    ownerhist = f.create_entity("IfcOwnerHistory",
        OwningUser=f.create_entity("IfcPersonAndOrganization",
            ThePerson=f.create_entity("IfcPerson", Identification="MEP", FamilyName="Coord", GivenName="DCM"),
            TheOrganization=f.create_entity("IfcOrganization", Name="DCM")),
        OwningApplication=f.create_entity("IfcApplication",
            ApplicationDeveloper=f.create_entity("IfcOrganization", Name="DCM"),
            Version="1.0", ApplicationFullName="DCM builder", ApplicationIdentifier="dcm"),
        State="READWRITE", ChangeAction="ADDED", LastModifiedDate=0, CreationDate=0)
    wcs = f.create_entity("IfcAxis2Placement3D",
        Location=f.create_entity("IfcCartesianPoint", Coordinates=(0.0,0.0,0.0)),
        Axis=f.create_entity("IfcDirection",(0.0,0.0,1.0)),
        RefDirection=f.create_entity("IfcDirection",(1.0,0.0,0.0)))
    repctx = f.create_entity("IfcGeometricRepresentationContext", ContextType="Model",
                             CoordinateSpaceDimension=3, Precision=1.0, WorldCoordinateSystem=wcs)
    proj = f.create_entity("IfcProject", GlobalId=gid(), OwnerHistory=ownerhist,
                           Name="DataHall", Description="dc_model hall_seed000_d000",
                           UnitsInContext=uctx, RepresentationContexts=[repctx])
    site = f.create_entity("IfcSite", GlobalId=gid(), OwnerHistory=ownerhist, Name="Site")
    bldg = f.create_entity("IfcBuilding", GlobalId=gid(), OwnerHistory=ownerhist, Name="Hall")
    storey = f.create_entity("IfcBuildingStorey", GlobalId=gid(), OwnerHistory=ownerhist,
                             Name="Data Hall Floor", Description="Raised access floor level")
    f.create_entity("IfcRelAggregates", GlobalId=gid(), OwnerHistory=ownerhist,
                     RelatingObject=proj, RelatedObjects=[site])
    f.create_entity("IfcRelAggregates", GlobalId=gid(), OwnerHistory=ownerhist,
                     RelatingObject=site, RelatedObjects=[bldg])
    f.create_entity("IfcRelAggregates", GlobalId=gid(), OwnerHistory=ownerhist,
                     RelatingObject=bldg, RelatedObjects=[storey])
    storey_place = local_placement(f, 0,0,0)
    storey.ObjectPlacement = storey_place
    def _box(wx,wy,wz): return box_shape(f,wx,wy,wz,ctx=repctx)

    contains = []
    # ---- slab (structural floor at FF base, below access floor) ----
    slab_place = local_placement(f, ROOM_X/2, ROOM_Y/2, -AFF_HEIGHT, rel=storey_place)
    slab = f.create_entity("IfcSlab", GlobalId=gid(), OwnerHistory=ownerhist, Name="Structural Slab",
                           ObjectPlacement=slab_place, Representation=_box(ROOM_X, ROOM_Y, AFF_HEIGHT),
                           PredefinedType="FLOOR")
    contains.append(slab)
    # ceiling slab (soffit)
    ceil_place = local_placement(f, ROOM_X/2, ROOM_Y/2, SLAB_SOFFIT, rel=storey_place)
    ceil = f.create_entity("IfcSlab", GlobalId=gid(), OwnerHistory=ownerhist, Name="Ceiling Slab",
                           ObjectPlacement=ceil_place, Representation=box_shape(f, ROOM_X, ROOM_Y, 300.0),
                           PredefinedType="ROOF") if False else None
    # ---- perimeter walls ----
    for (cx,cy,wx,wy,name) in [(ROOM_X/2,WALL_T/2,ROOM_X,WALL_T,"Wall-S"),
                               (ROOM_X/2,ROOM_Y-WALL_T/2,ROOM_X,WALL_T,"Wall-N"),
                               (WALL_T/2,ROOM_Y/2,WALL_T,ROOM_Y,"Wall-W"),
                               (ROOM_X-WALL_T/2,ROOM_Y/2,WALL_T,ROOM_Y,"Wall-E")]:
        wplace = local_placement(f, cx, cy, SLAB_SOFFIT/2, rel=storey_place)
        wall = f.create_entity("IfcWall", GlobalId=gid(), OwnerHistory=ownerhist, Name=name,
                                ObjectPlacement=wplace, Representation=_box(wx, wy, SLAB_SOFFIT+300),
                                PredefinedType="STANDARD")
        contains.append(wall)
    # ---- access floor covering ----
    afplace = local_placement(f, ROOM_X/2, ROOM_Y/2, -15.0, rel=storey_place)
    aff = f.create_entity("IfcCovering", GlobalId=gid(), OwnerHistory=ownerhist, Name="Access Floor",
                          ObjectPlacement=afplace, Representation=_box(ROOM_X, ROOM_Y, 30.0),
                          PredefinedType="FLOORING")
    contains.append(aff)
    # ---- columns (full clear height) ----
    for (cx,cy) in COLS:
        cplace = local_placement(f, cx, cy, SLAB_SOFFIT/2, rel=storey_place)
        col = f.create_entity("IfcColumn", GlobalId=gid(), OwnerHistory=ownerhist, Name="Column",
                              ObjectPlacement=cplace, Representation=_box(COL_S, COL_S, COL_H),
                              PredefinedType="COLUMN")
        contains.append(col)
        add_pset(f, col, "Pset_DCM_Column", [("GridX", cx),("GridY",cy)], ownerhist)
    # ---- cabinets ----
    rack_count = 0
    for r in range(N_ROWS):
        for c in range(N_CAB_PER_ROW):
            cx = CAB_X0 + CAB_W/2 + c*CAB_W
            cy = ROW_YC[r]
            cplace = local_placement(f, cx, cy, CAB_H/2, rel=storey_place)
            rack = f.create_entity("IfcFurniture", GlobalId=gid(), OwnerHistory=ownerhist,
                                   Name="RACK-%02d-%02d"%(r,c), ObjectType="Rack",
                                   ObjectPlacement=cplace, Representation=_box(CAB_W, CAB_D, CAB_H),
                                   PredefinedType="USERDEFINED")
            contains.append(rack)
            add_pset(f, rack, "Pset_DCM_Rack",
                     [("RackNumber", rack_count),("Row", r),("Position", c),
                      ("FaceDirection", "N" if r%2==0 else "S")], ownerhist)
            rack_count += 1
    results["cabinets"]["built"]=rack_count
    # ---- CRAH units ----
    crah_idx=0
    for xs, basey in [(CRAH_XS, CRAH_TOP_Y),(CRAH_XS, CRAH_BOT_Y)]:
        for cx in xs:
            cy = basey
            cplace = local_placement(f, cx, cy, CRAH_H/2, rel=storey_place)
            crah = f.create_entity("IfcSpaceHeater", GlobalId=gid(), OwnerHistory=ownerhist,
                                   Name="CRAH-%d"%crah_idx, ObjectType="CRAH",
                                   ObjectPlacement=cplace, Representation=_box(CRAH_W, CRAH_D, CRAH_H),
                                   PredefinedType="USERDEFINED")
            contains.append(crah)
            add_pset(f, crah, "Pset_DCM_CRAH", [("Unit",crah_idx),("X",cx),("Y",cy)], ownerhist)
            crah_idx+=1
    results["crahs"]={"count":crah_idx}
    # ---- PDUs ----
    for i,(cx,cy) in enumerate([PDU1_C,PDU2_C]):
        pplace = local_placement(f, cx, cy, PDU_H/2, rel=storey_place)
        pdu = f.create_entity("IfcElectricDistributionBoard", GlobalId=gid(), OwnerHistory=ownerhist,
                              Name="PDU-%d"%i, ObjectType="PDU",
                              ObjectPlacement=pplace, Representation=_box(PDU_W, PDU_D, PDU_H),
                              PredefinedType="DISTRIBUTIONBOARD")
        contains.append(pdu)
        add_pset(f, pdu, "Pset_DCM_PDU", [("Unit",i),("X",cx),("Y",cy),("DedicatedCHWExclusion_mm",1800.0)], ownerhist)
    # ---- containment roofs over cold aisles ----
    for yc in AISLE_YC:
        cplace = local_placement(f, (CAB_X0+CAB_X1)/2, yc, CONTAIN_Z-5, rel=storey_place)
        cont = f.create_entity("IfcBuildingElementProxy", GlobalId=gid(), OwnerHistory=ownerhist,
                               Name="Containment", ObjectType="ContainmentRoof",
                               ObjectPlacement=cplace, Representation=_box(CAB_X1-CAB_X0, AISLE_W, 10.0),
                               PredefinedType="USERDEFINED")
        contains.append(cont)
    # ---- sprinkler heads ----
    spk_idx=0
    for sx in SPK_XS:
        for sy in SPK_YS:
            splace = local_placement(f, sx, sy, DEFLECTOR_Z, rel=storey_place)
            spk = f.create_entity("IfcFireSuppressionTerminal", GlobalId=gid(), OwnerHistory=ownerhist,
                                  Name="SPK-%d"%spk_idx, ObjectType="SprinklerHead",
                                  ObjectPlacement=splace, Representation=_box(80.0, 80.0, 20.0),
                                  PredefinedType="SPRINKLERDEFLECTOR")
            contains.append(spk)
            add_pset(f, spk, "Pset_DCM_Sprinkler",
                     [("Unit",spk_idx),("X",sx),("Y",sy),("DeflectorZ",DEFLECTOR_Z),
                      ("ClearBelow_mm",CLEAR_BELOW_DEFLECTOR)], ownerhist)
            spk_idx+=1
    results["sprinklers"]={"count":spk_idx}
    # ---- service segments ----
    def make_seg(s, cls, name, otype, w, h, ro):
        x1,y1,z1,x2,y2,z2 = s
        mx,my,mz=(x1+x2)/2,(y1+y2)/2,(z1+z2)/2
        place = local_placement(f, mx,my,mz, rel=storey_place)
        if ro is not None:
            if abs(y2-y1)>0:
                rep = _box(2*ro, abs(y2-y1), 2*ro)
            else:
                rep = _box(abs(x2-x1), 2*ro, 2*ro)
        else:
            if abs(y2-y1)>0:
                rep = _box(w, abs(y2-y1), h)
            else:
                rep = _box(abs(x2-x1), w, h)
        e = f.create_entity(cls, GlobalId=gid(), OwnerHistory=ownerhist, Name=name,
                            ObjectType=otype, ObjectPlacement=place, Representation=rep,
                            PredefinedType="USERDEFINED")
        contains.append(e)
        return e
    tray_elems=[]; busway_elems=[]; chw_elems=[]
    for i,s in enumerate(tray_segs):
        tray_elems.append(make_seg(s,"IfcCableCarrierSegment","Tray-%d"%i,"CableTray",TRAY_W,TRAY_H,None))
        add_pset(f, tray_elems[-1],"Pset_DCM_ServiceSegment",[("Service","TelecomTray"),("Elevation",TRAY_Z),("Width",TRAY_W),("Height",TRAY_H)],ownerhist)
    for i,s in enumerate(busway_segs):
        busway_elems.append(make_seg(s,"IfcCableSegment","Busway-%d"%i,"Busway",BUSWAY_W,BUSWAY_H,None))
        add_pset(f, busway_elems[-1],"Pset_DCM_ServiceSegment",[("Service","PowerBusway"),("Elevation",BUSWAY_Z),("Width",BUSWAY_W),("Height",BUSWAY_H)],ownerhist)
    for i,s in enumerate(chw_segs):
        chw_elems.append(make_seg(s,"IfcPipeSegment","CHW-%d"%i,"ChilledWater",CHW_OD,CHW_OD,CHW_RO))
        add_pset(f, chw_elems[-1],"Pset_DCM_ServiceSegment",[("Service","ChilledWater"),("Elevation",CHW_Z),("OD",CHW_OD),("Insulation",CHW_INS),("EffectiveRO",CHW_RO)],ownerhist)
    # ---- systems ----
    sys_tray = f.create_entity("IfcDistributionSystem", GlobalId=gid(), OwnerHistory=ownerhist,
                               Name="Telecom Tray", ObjectType="CableTray", LongName="Overhead telecom cable tray")
    sys_bus = f.create_entity("IfcDistributionSystem", GlobalId=gid(), OwnerHistory=ownerhist,
                              Name="Power Busway", ObjectType="Busway", LongName="Overhead power busway")
    sys_chw = f.create_entity("IfcDistributionSystem", GlobalId=gid(), OwnerHistory=ownerhist,
                              Name="Chilled Water", ObjectType="ChilledWater", LongName="Overhead chilled-water pipe")
    for sys,elems in [(sys_tray,tray_elems),(sys_bus,busway_elems),(sys_chw,chw_elems)]:
        f.create_entity("IfcRelAssignsToGroup", GlobalId=gid(), OwnerHistory=ownerhist,
                         RelatedObjects=elems, RelatedObjectsType="PRODUCT", RelatingGroup=sys)
    # ---- containment in storey ----
    f.create_entity("IfcRelContainedInSpatialStructure", GlobalId=gid(), OwnerHistory=ownerhist,
                     RelatingStructure=storey, RelatedElements=contains)
    f.write(ifc_path)
    return f

def local_placement(f, x_mm, y_mm, z_mm, rel=None):
    origin = f.create_entity("IfcCartesianPoint", Coordinates=(x_mm/1000.0, y_mm/1000.0, z_mm/1000.0))
    axis = f.create_entity("IfcDirection", (0.0, 0.0, 1.0))
    ref = f.create_entity("IfcDirection", (1.0, 0.0, 0.0))
    ap = f.create_entity("IfcAxis2Placement3D", Location=origin, Axis=axis, RefDirection=ref)
    return f.create_entity("IfcLocalPlacement", PlacementRelTo=rel, RelativePlacement=ap)

def box_shape(f, wx, wy, wz, ctx=None):
    rect = f.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=float(wx), YDim=float(wy))
    porg = f.create_entity("IfcCartesianPoint", (0.0, 0.0))
    pref = f.create_entity("IfcDirection", (1.0, 0.0))
    rect.Position = f.create_entity("IfcAxis2Placement2D", Location=porg, RefDirection=pref)
    ext = f.create_entity("IfcExtrudedAreaSolid", SweptArea=rect, Position=None,
                          ExtrudedDirection=f.create_entity("IfcDirection", (0.0,0.0,1.0)), Depth=float(wz))
    rep = f.create_entity("IfcShapeRepresentation", ContextOfItems=ctx,
                          RepresentationType="SweptSolid", RepresentationIdentifier="Body", Items=[ext])
    return f.create_entity("IfcProductDefinitionShape", Representations=[rep])

def add_pset(f, elem, pname, props, ownerhist):
    plist=[]
    for nm,val in props:
        if isinstance(val,bool): nv=f.create_entity("IfcBoolean", val)
        elif isinstance(val,int): nv=f.create_entity("IfcInteger", val)
        elif isinstance(val,float): nv=f.create_entity("IfcReal", val)
        else: nv=f.create_entity("IfcLabel", str(val))
        plist.append(f.create_entity("IfcPropertySingleValue", Name=nm, NominalValue=nv))
    pset=f.create_entity("IfcPropertySet", GlobalId=ifcopenshell.guid.new(), OwnerHistory=ownerhist, Name=pname, HasProperties=plist)
    f.create_entity("IfcRelDefinesByProperties", GlobalId=ifcopenshell.guid.new(), OwnerHistory=ownerhist,
                     RelatedObjects=[elem], RelatingPropertyDefinition=pset)

# ---- main ----
if __name__ == "__main__":
    ifc_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.ifc")
    os.makedirs(os.path.dirname(os.path.abspath(ifc_path)), exist_ok=True)
    f = build(ifc_path)
    # validate
    lg = validate.json_logger()
    try:
        validate.validate(f, lg, express_rules=True)
        errs = [{"type":s.get("type"),"message":s.get("message"),"attribute":s.get("attribute")} for s in lg.statements if s.get('level')=='error']
    except Exception as ve:
        errs = [{"message":"validate-exception: "+str(ve)}]
    results["ifc_validation_errors"] = errs if errs else []
    # write diagnostics next to IFC
    rj = os.path.join(os.path.dirname(os.path.abspath(ifc_path)), "results.json")
    with open(rj,"w") as fh: json.dump(results, fh, indent=2)
    # reconciliation log
    recon = {
        "A-101": {"room_overall": "27000 x 21000 mm", "applied": {"room_x":ROOM_X,"room_y":ROOM_Y,"cabinets":N_ROWS*N_CAB_PER_ROW}},
        "A-301": {"clear_height_mm": CLEAR_HEIGHT, "slab_soffit_z": SLAB_SOFFIT, "applied":{"access_floor_plenum":AFF_HEIGHT}},
        "A-601": {"cabinet": "600 x 1200 x 2000 mm", "count":128, "applied":{"w":CAB_W,"d":CAB_D,"h":CAB_H}},
        "A-602": {"cable_tray_width_mm": TRAY_W, "containment_roof_z": CONTAIN_Z, "applied":{"tray_w":TRAY_W}},
        "M-101": {"chw_pipe_od_mm": CHW_OD, "insulation_mm": CHW_INS, "entry": "right wall", "applied":{"od":CHW_OD,"ins":CHW_INS}},
        "E-101": {"busway_section_mm": BUSWAY_W, "pdu_exclusion_mm": 1800, "entry":"right wall","applied":{"busway_w":BUSWAY_W}},
        "F-101": {"sprinkler_spacing_mm":3000, "deflector_z": DEFLECTOR_Z, "clear_below_deflector_mm":CLEAR_BELOW_DEFLECTOR},
        "code": results["code"],
    }
    rj2 = os.path.join(os.path.dirname(os.path.abspath(ifc_path)), "reconciliation.json")
    with open(rj2,"w") as fh: json.dump(recon, fh, indent=2)
    print("IFC written to", ifc_path)
    print("Validation:", "PASS" if not errs else ("FAIL "+str(list(errs)[:5])))
    print("Lengths mm:", results["length_mm"])
