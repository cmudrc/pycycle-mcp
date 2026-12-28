"""The engine is sized, in order, to a caller's design thrust, then a design
thrust the file states, then the drag of the last run, then the take-off
thrust; and the result says which."""

from pycycle_mcp import cpacs_adapter as a

CPACS = """<?xml version="1.0"?>
<cpacs><header><name>t</name><version>1</version><cpacsVersion>3.2</cpacsVersion></header>
<vehicles><aircraft><model uID="m"><name>test</name><reference><area>122.4</area><length>4.2</length></reference>
<analysisResults>
<aero><solver>su2_cfd</solver><mach>0.70</mach><aoaDeg>2.0</aoaDeg><coefficients><CL>0.3</CL><CD>0.03</CD></coefficients></aero>
{sizing}
</analysisResults></model></aircraft></vehicles></cpacs>"""
SIZING = """<engineSizing><designThrustN>56000</designThrustN>
<designThrustSource>design A cruise drag at 72,500 kg from the reference sweep ref_chord40</designThrustSource>
<bypassRatio>5.7</bypassRatio><bypassRatioSource>ICAO databank, CFM56-5B4/3</bypassRatioSource></engineSizing>"""


def test_file_design_thrust_is_read_with_its_source_and_bypass_ratio():
    got = a.read_from_cpacs(CPACS.format(sizing=SIZING), {"mach": 0.78, "altitude_ft": 35000.0})
    assert abs(got["design_thrust_file_lbf"] - 56000 * 0.224809) < 1e-6
    assert got["design_thrust_source"].startswith("design A cruise drag")
    assert got["bpr00"] == 5.7


def test_precedence_and_basis_text():
    file_inputs = a.read_from_cpacs(CPACS.format(sizing=SIZING), {"mach": 0.78, "altitude_ft": 35000.0})
    assert a.design_thrust_basis(file_inputs).startswith("design thrust stated in the file")
    assert a.design_thrust_basis({**file_inputs, "design_thrust_lbf": 10000.0}).startswith(
        "design thrust given by the caller"
    )
    drag_only = a.read_from_cpacs(CPACS.format(sizing=""), {"mach": 0.70, "altitude_ft": 35000.0})
    assert a.design_thrust_basis(drag_only).startswith("sized to the drag of the last SU2 run")
    assert a.design_thrust_basis({}) == "no basis: nothing to size the engine from"


def test_mach_mismatch_does_not_apply_when_the_file_states_a_design_thrust():
    with_file = a.read_from_cpacs(CPACS.format(sizing=SIZING), {"mach": 0.78, "altitude_ft": 35000.0})
    assert a._aero_mach_mismatch(with_file) is None
    without = a.read_from_cpacs(CPACS.format(sizing=""), {"mach": 0.78, "altitude_ft": 35000.0})
    assert without["cd_aero_mach"] == 0.70
    assert a._aero_mach_mismatch(without)["error"]["type"] == "inconsistent_inputs"
