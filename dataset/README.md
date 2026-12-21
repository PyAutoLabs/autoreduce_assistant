# dataset/

One folder per target, holding what is needed to reproduce its reduction: the `TargetSpec` saved
as `target.yaml`, and any notes on the exposures.

Never commit FITS files here (they are gitignored). Reduced datasets are written to
`output/<target>/`, and the `TargetSpec` makes them again.
