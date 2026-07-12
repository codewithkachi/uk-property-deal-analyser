import pytest

from property_analyser.rents import normalise_name


@pytest.mark.parametrize(
    ("ons_name", "ppd_name"),
    [
        ("Bristol, City of", "CITY OF BRISTOL"),
        ("Kingston upon Hull, City of", "CITY OF KINGSTON UPON HULL"),
        ("Herefordshire, County of", "COUNTY OF HEREFORDSHIRE"),
        ("Newcastle upon Tyne", "NEWCASTLE UPON TYNE"),
        ("St. Helens", "ST HELENS"),
        ("King's Lynn and West Norfolk", "KINGS LYNN AND WEST NORFOLK"),
        ("Rhondda Cynon Taf", "RHONDDA CYNON TAFF"),
        ("Telford and Wrekin", "WREKIN"),
        ("Vale of Glamorgan", "THE VALE OF GLAMORGAN"),
    ],
)
def test_ons_and_ppd_names_meet(ons_name, ppd_name):
    assert normalise_name(ons_name) == normalise_name(ppd_name)
