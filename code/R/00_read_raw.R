# 00_read_raw.R : read one deposited data file with the SPSS user-missing codes kept as values.
# Sourced by 00_setup.R (the pipeline) and by 00a_source_metadata.R (the source metadata the crosswalk builder needs),
# so that both read a deposit in exactly the same way.  Needs haven.
read_raw <- function(path, encoding, codes = "") {
  if (grepl("\\.por$", path, ignore.case = TRUE)) {
    d <- read_por(path, user_na = TRUE)                 # keep SPVA user-missing codes as values
  } else {
    d <- read_sav(path, encoding = if (encoding == "utf-8-double") "UTF-8" else encoding, user_na = TRUE)
  }
  if (nzchar(codes)) d <- fill_codes(d, codes)
  d
}
# A deposit can hold the same data file in two formats of which one lost the missing-value codes (SIM 2006: the .sav
# holds system-missing where the .por holds -5, -7, -3, -2, -9 or -4; decisions s. 42).  The values are read from the
# main file and every empty numeric cell takes the code the second file holds there.  The two files must be the same
# file: same variables in the same order, same number of rows, and no differing value where both hold one (the reader
# returns the non-integers of a portable file with the last binary digit off, hence the tolerance).  Returns the main
# file with the codes filled in and the declared missing values of the second file (attributes na_values, na_range).
fill_codes <- function(d, codes_path) {
  q <- if (grepl("\\.por$", codes_path, ignore.case = TRUE)) read_por(codes_path, user_na = TRUE) else read_sav(codes_path, user_na = TRUE)
  if (!identical(names(d), names(q)) || nrow(d) != nrow(q)) stop(sprintf("%s: not the same variables and rows as the main file", basename(codes_path)))
  n_fill <- 0
  for (v in names(d)) {
    x <- d[[v]]; y <- q[[v]]
    if (is.character(x)) { if (!identical(as.vector(x), as.vector(y))) stop(sprintf("%s: string variable %s differs between the two files", basename(codes_path), v)); next }
    a <- as.vector(unclass(x)); b <- as.vector(unclass(y)); attributes(a) <- NULL; attributes(b) <- NULL
    both <- !is.na(a) & !is.na(b)
    if (any(abs(a[both] - b[both]) > 1e-9 * pmax(1, abs(a[both])))) stop(sprintf("%s: %s holds different values in the two files", basename(codes_path), v))
    if (any(!is.na(a) & is.na(b))) stop(sprintf("%s: %s is empty in the second file where the main file holds a value", basename(codes_path), v))
    e <- is.na(a) & !is.na(b)
    nv <- attr(y, "na_values"); nr <- attr(y, "na_range")
    if (any(e)) {
      declared <- (if (!is.null(nv)) b[e] %in% nv else FALSE) | (if (!is.null(nr)) b[e] >= nr[1] & b[e] <= nr[2] else FALSE)
      if (!all(declared)) stop(sprintf("%s: %s is empty in the main file where the second file holds a value that it does not declare missing", basename(codes_path), v))
      a[e] <- b[e]; n_fill <- n_fill + sum(e)
    }
    if (anyNA(a)) stop(sprintf("%s: %s is empty in both files", basename(codes_path), v))
    # the declared missing values are those of the second file (also where no cell of the variable uses them)
    at <- attributes(x); at$na_values <- nv; at$na_range <- nr
    x <- a; attributes(x) <- at; d[[v]] <- x
  }
  attr(d, "codes_filled") <- n_fill
  d
}
