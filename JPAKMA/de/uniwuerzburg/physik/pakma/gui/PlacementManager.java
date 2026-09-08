package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;

/**
 * Der Placement-Manager ist - wie der Name sagt - zur Umrechnung von
 * Koordinaten bei der Plazierung von Widgets zust�ndig. Im
 * einfachsten Fall bleiben die Koordinaten unver�ndert, was einer
 * freien Plazierung entspricht.
 *
 * @see WidgetPanel
 * @version $Revision: 1.2 $
 **/

public interface PlacementManager {
    /**
     * Bildet den Punkt <code>p</code> auf ein Zielkoordinatensystem
     * ab
     *
     * @param p ein <code>Point</code>; Achtung: die Attribute dieses
     *          Objektes werden ver�ndert
     * @return das �bergebene <code>Point</code>-Exemplar
     **/
    public Point convert( Point p );
}
