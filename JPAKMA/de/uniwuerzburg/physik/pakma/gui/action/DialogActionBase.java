package de.uniwuerzburg.physik.pakma.gui.action;

import de.uniwuerzburg.physik.pakma.model.WidgetModel;

public class DialogActionBase extends ActionStrategy {
    protected WidgetModel model;

    public DialogActionBase( WidgetModel model ) {
        super();
        this.model = model;
    }
}
