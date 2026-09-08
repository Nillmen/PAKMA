package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;

/**
 * GridPlacement bildet die Koordinaten auf ein Gitterraster ab
 *
 * @see PlacementManager
 * @version $Revision: 1.3 $
 **/

public class GridPlacement implements PlacementManager {
    protected int gap;

    public GridPlacement( int gap ) {
        this.gap = gap;
    }

    public Point convert( Point p ) {
        //if ( p.x>=0 ) p.x -= p.x%gap; else p.x += (-p.x)%gap + gap;
        //if ( p.y>=0 ) p.y -= p.y%gap; else p.x += (-p.y)%gap + gap;
        p.x -= p.x%gap;
        p.y -= p.y%gap;
        return p;
    }
}
