package de.uniwuerzburg.physik.pakma.gui.widget;

import de.uniwuerzburg.physik.pakma.model.*;

public class PreviewPresentationWidget extends PreviewWidget {
    public PreviewPresentationWidget() {
        super();
    }

    public PreviewPresentationWidget( WidgetModel model ) {
        super( model );
    }
        
    protected String getSelector() {
        return "GR";
    }
}
