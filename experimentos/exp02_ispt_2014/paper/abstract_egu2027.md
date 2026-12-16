# Resumo para a EGU General Assembly 2027

> Rascunho para revisão dos coautores. **Não submeter sem o ok** do Pablo Lara e do Prof. Carlos Alexandre.
> Antes de submeter, conferir na página da EGU27: o limite de palavras ou caracteres, a sessão escolhida
> (ML em sismologia ou monitoramento sísmico/EEW), a taxa de processamento do resumo e a filiação do primeiro autor.
> Prazo dos resumos: 12/01/2027, 13:00 CET.
> Contagem: cerca de 330 palavras (só o corpo do resumo).

**Title:** E3WS at a station with a failed horizontal channel: Isla de la Plata, Ecuador

**Authors:** Henrique A. Raulino (1, ORCID 0009-0001-7366-4583, henrique.raulino@alu.ufc.br), Pablo Lara (2, ORCID 0000-0003-3357-6471, pablo.elara@ieee.org), Carlos Alexandre R. Fernandes (3, ORCID 0000-0002-9933-9930, alexandrefernandes@ufc.br)
(1) PPGEEC, Federal University of Ceará, Fortaleza, Brazil; (2) Earth and Environmental Sciences Division (EES-17), Los Alamos National Laboratory, Los Alamos, NM, USA; (3) PPGEEC, Federal University of Ceará, Fortaleza, Brazil *(afiliação 2 tirada do ORCID; confirmar com os coautores)*

---

Single-station machine-learning systems for earthquake early warning, such as E3WS, use general picking and source models but need a detector retrained with the noise of each new station. We report the transfer of E3WS to station ISPT (Isla de la Plata, Ecuador), which lies above the area of recurrent slow slip events of central Ecuador, for the year 2014. In that year the east component of ISPT was frozen from January to early July.

The detector distributed with E3WS, trained for a station in Peru, labelled 44.7% of the noise windows at ISPT as P waves, so retraining was necessary. We retrained two XGBoost detectors with 900,000 noise windows from 24 days of 2014 and the official E3WS earthquake set: one with the three components (3C) and one with only the north and vertical components (NZ). On a random 90/10 window test both scored above 99.9%. On 13 independent whole days, however, the 3C detector triggered on only 2 of 9 catalog events (M 3.5 or larger, within 200 km) and on none of the 5 events recorded while the east component was frozen, including an M4.6 at 14 km. The NZ detector triggered on 5 of 9 events, on all 3 within 100 km, with one false alarm in 13 days caused by an instrument glitch. With all channels healthy (July to December), the 3C detector produced no false alarm in 6 continuous days. Feeding the picker with a copy of the north component in place of the frozen one reduced the P-pick error from 0.56 s to 0.07 s (n = 10).

We interpret the 3C failure as shortcut learning: in the training data, a frozen east channel occurred only in noise. The sample is small, but the lessons are general: split noise by day, validate transferred detectors on whole independent days, and check channel integrity before building the noise set. The detectors remain insensitive to events below about M3, which is the next challenge for relating seismicity to slow slip.
