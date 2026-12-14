# Cripolampa - wariant "cala postac" na sciane, sylwetka wg obrazka referencyjnego

Lampa 187 x 363 x 40 mm. Siatka pikseli 16,7 mm (pasek 60 LED/m):
glowa 8 x 8, tulow 6 x 12 (wezszy o 1 kolumne z kazdej strony), stopy 3 x 3 wystajace na boki.
148 diod WS2812B w pionowych kolumnach. Front w calosci przezroczysty, czarna jest tylko rama (kontur 10 mm),
ktora oddziela tez glowe od tulowia - tak jak na obrazku.

## Pliki (out/)
- `cripolampa_postac_zlozenie.step` - cale zlozenie do Fusion 360.
- `glowa_*` i `tulow_stopy_*` (.stl/.step) - dwa segmenty, kazdy miesci sie na stole 256 mm.
- `ledmap.json` - mapa diod dla WLED (macierz 10 x 20, -1 = brak piksela).
- `../cripolampa_postac.py` - model parametryczny CadQuery (BODY_G, FOOT_G, FOOT_ROWS, GRID, DEPTH...).

## Czesci na segment
| Czesc | Material |
| rama_czarna | PETG/PLA czarny, druk kolnierzem do stolu, bez podpor |
| front_PETG_natural + front_czarne_linie | jeden obiekt dwukolorowy: PETG naturalny 1,6 mm + delikatna siatka pikseli 0,8 mm z czarnego filamentu ramy, wtopiona 0,4 mm w lico (front drukowany licem do stolu, 100% wypelnienia) |
| przegrody_biale | PLA/PETG bialy, 24 mm (odleglosc LED - dyfuzor) |
| plyta_LED | PLA bialy, kanaly 10,6 mm na pionowe paski |
| pokrywa_tylna | dowolny; zebra dociskaja plyte LED |

## Montaz
1. Glowa siedzi na scianach tulowia: 4 kolki 3 mm + klej (CA lub epoksyd). Przewody przechodza przez otwor w spodzie glowy.
2. Do kazdego segmentu od tylu: front, przegrody, plyta LED z paskami, pokrywa (wtopki M3, wkrety M3x8 wpuszczane).
3. Sterownik (ESP32-C3) na dystansach w pokrywie tulowia. Kabel zasilania wchodzi od dolu miedzy stopami (6,4 mm), przycisk w prawej scianie tulowia (7 mm).
4. Lancuch danych (zmiana 9.12.2026, patrzac na front): sterownik -> tulow ze stopami (kolumny od prawej, start prawa stopa dol, pionowa serpentyna) -> z ostatniej kolumny lewej stopy do glowy (start prawy dol, serpentyna w lewo); zgodnie z ledmap.json.
5. Zasilacz 5 V 6 A, limit pradu w WLED ok. 4 A, zasilanie doprowadzone do obu segmentow.
6. Na scianie: 4 dziurki od klucza (po 2 w glowie i tulowiu) na wkrety z lbem do 8 mm, albo tasma dwustronna.
