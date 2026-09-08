package de.uniwuerzburg.physik.pakma.gui.widget;

import de.uniwuerzburg.physik.pakma.model.*;


public abstract class ConnectionWidgetBase extends Widget {
    public ConnectionWidgetBase() {
        super();
    }

    public ConnectionWidgetBase( WidgetModel model ) {
        super( model );
    }

    public WidgetModifier getMoveModifier() {
        return null;
    }

    public WidgetModifier getResizeModifier() {
        return null;
    }

    public WidgetModifier getRotateModifier() {
        return null;
    }
}
