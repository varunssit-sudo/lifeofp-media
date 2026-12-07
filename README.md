# lifeofp-media

Public images for the Life of P Instagram account (@lifeofp.learning) and the LifeofP Facebook Page.

Instagram can only collect a photo from a public link, so this repo holds exactly that and nothing else:

- `carousel/<topic>-NN.jpg`: the worksheet pins from [lifeofpworksheets.com](https://lifeofpworksheets.com), redrawn at 1080x1350 (4:5) so Instagram accepts them in a carousel.
- `tools/make_images.py`: does the redrawing.
- The **Carousel images** workflow runs every night and adds images for any new worksheets.

The reels (Shorts) are not kept here: the posting job in the private lifeofp-videos repo uploads them straight to Instagram and Facebook.
