package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;

/**
 * FreePlacement ist der einfachste PlacementManager: die Koordinaten
 * bleiben unver�ndert
 *
 * @see PlacementManager
 * @version $Revision: 1.2 $
 **/

public class FreePlacement implements PlacementManager {
    public FreePlacement() {}
    public Point convert( Point p ) { return p; }
}
