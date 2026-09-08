//
//  SelectionEvent.java
//  jpakma
//
//  Created by Stefan Schoenberger on Sat Dec 14 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;

public class SelectionEvent {
    public final static int SELECTION_CLEAR = 0;
    public final static int SELECTION_ADD = 1;
    
    private SelectionManager selman;
    private int type;

    public SelectionEvent( SelectionManager selman, int type ) {
        this.selman = selman;
        this.type = type;
    }

    public SelectionManager getSource() {
        return selman;
    }

    public int getType() {
        return type;
    }
}
