# Troy's answers to the poster questions

Received 2026-12-17, before Eli's meeting with Troy. Answers the Troy list in
`asks-troy-kaira.md` (same numbering). Kept verbatim. What it means for the
poster is in `NOTES.md`, section "Troy's answers (2026-12-17): implications".

---

Answers to your poster questions

Here are my answers. For each question I've put what I know now, and
what I'll do if something is still missing. Several of the files you
asked for are on the JupyterHub, which I haven't been able to check
yet, so I'll look after our meeting.

One heads-up for today: the SkyPilot server now requires GitHub
sign-in, and my GitHub account isn't on the access list yet, so I
can't start a run from my side. If your account has access, we could
start one from yours. I'm asking Scott to add me.

Two corrections to my last email

1. I said nothing ran on Sep 4 except a test of the strip-by-strip
method. That was wrong. There was also a short Indo-Pacific training
run that day (3 epochs). It's probably the "no caching" test you
remember. It finished, but the saved files don't say whether caching
was off or how long it took, so I don't have that result.
2. You asked whether each tile was read once per epoch. Yes. The batch
size was 8, so 192 steps covers 256 days × 6 tiles, not 32 days. Each
tile-day is used once per epoch.

Also, that Sep 4 test overwrote the finished Indo-Pacific model in my
storage bucket, and six of its images, with the 3-epoch test model.
The 12 monthly Indo-Pacific images are still from the finished model.

1. Anything newer than Dec 10?
No, the Dec 10 push is the latest. One thing to watch if your agent
read the summary notebook: it says the IO.zarr dataset is PACE. It
isn't. IO.zarr is your Copernicus Arabian Sea dataset.

2. Global model files and best examples
Yes. Both files (the model and its settings file) are in my storage bucket.
Next step: I'll share both files after our meeting, and pick the best
strips and dates.
One thing to know: the model reads PACE data from NASA's cloud
storage, which only allows access from AWS's us-west-2 region.
Redrawing works on a CPU if your hub runs there. The existing images
show standardized values, so redraw them in chlorophyll units for the
poster.

3. Tiling artifact figure
The trained models for each tile size are saved in the shared folder
on the Hub (/home/jovyan/shared-public/mindthegap/models/).
Next step: I'll check the Hub and send you either the saved
predictions or the figure re-saved at 300 dpi.

4. Temporal leak (bar chart)
Your setup is right: PACE Arabian Sea, 3-day composites, 40%
fake-cloud coverage, time_sigma 1.5, one seed. Two details to add: the
clouds were about 6 pixels across, and this ran before we changed the
loss to score only hidden pixels. The result: using the neighboring
days helped about 21% when fake clouds changed independently each day,
but only about 4% when they persisted from day to day like real
clouds.
Next step: the four result files and the chart script are on the Hub,
not in the repo. I'll find them and send them.

5. Patch strategies, 5 seeds
Averages over 5 seeds: grid patches 0.273 and 0.279 beat coast 0.308,
random 0.311 and ocean-random 0.316. The grid results also varied less
from seed to seed. This was also run before the loss change.
Next step: I'll get the individual seed results from the Hub and send them.

6. Where "~1%" comes from
It's the daily-error plot in nb4 (cell 21). I trained the same model
four different ways on the Arabian Sea and tested it on 2019. The
average errors were 0.785, 0.776, 0.786 and 0.783. That's a spread of
1.3%, so "about 1%" is fair. It shows the four ways of training give
the same model. It says nothing about whether the model is good.
Caveats: one seed, and batch sizes differed between runs.

7. Which results are current?
Use the results from after the loss change, where the loss scores only
the hidden pixels. That includes the "Not solved yet" numbers: on
daily data, the U-Net is about tied with persistence (0.205 vs 0.196).
Results 4 and 5 above came from before the change, so their
comparisons still hold, but don't mix their numbers with the newer
ones. The large-region SkyPilot models were never compared against
persistence, so show them as "it scales," not as evidence that it
works better.

8. Error vs gap size
The code is in nb9 (9-Copernicus_Plankton.ipynb), "Cloud-size
ablation" section. It's one run per cloud size, one seed. There's a
problem to fix before it goes on the poster: persistence was scored
only on pixels where yesterday's value exists, but the U-Net was
scored on all hidden pixels, including about 16% harder ones. That
isn't a fair comparison.
Next step: I'm happy to re-run it with several seeds, scoring every
method on the same pixels.

9. Swath vs cloud mask figure
Region: PACE Arabian Sea (31-5°N, 42-80°E), 3-day composites starting
March 2024, from nb7. The 40% is the fake-cloud coverage we set.
Next step: the exact date isn't saved in the repo. I'll check the Hub.
If I can't find it, any date can be redrawn from the PACE store with
the nb7 code.

10. Before/after picture
Next step: I'll look through the images and send you my pick after our meeting.

11. Affiliation
Yes, Troy Russo, UW Departments of Statistics and Mathematics, is correct.

Thanks,
Troy

---

## Follow-up (2026-12-18): what is missing from the poster?

Eli asked Troy whether the poster leaves out anything important he had to solve.
His answer, verbatim:

* the artifacts was a big piece
* mention why you would tile? Won't fit into memory otherwise, but that leads to weird artifacts.  GPU & RAM
* tried different tiling designs: overlapping, random tiles, regular. But ratio of tile size to cloud size was the key
* clouds: size somewhat motivated by real clouds. Auto-correlation was big but also made it harder to train when there were prev/next days.
* persistence as a metric = using the pixel value observed the previous day. Might have used next day (check). It was hard, or impossible, to beat persistence however... often able to meet persistence.
* for the global fit, daily data. 4 days before and 4 days after in the explanatory model.
