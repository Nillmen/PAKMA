// PropertyDialogSheets, die IA-Unterstuetzung nutzen wollen,
// muessen nur von PropertyDialogSheetIA statt von PropertyDialogSheet abgeleitet werden
// und die getStandardInputTarget() Methode implementieren

package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;

public interface InputAssistanceUser {
    /**
     * Wird von InputAssistance aufgerufen
     **/
    public void notifyOfInputString( String s );

    /**
     * Dieses Component bekommt die Eingaben
     **/
    public JComponent getStandardInputTarget();
}
