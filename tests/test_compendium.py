from cymod.compendium import STS


def test_compendium_formats_wiki_markup():
    assert STS.format_text("[3|5] $Damage<br>@IE") == "3 **Damage**\n🔴"
    assert STS.format_text("[3|5] $Damage", upgraded=True) == "5 **Damage**"
