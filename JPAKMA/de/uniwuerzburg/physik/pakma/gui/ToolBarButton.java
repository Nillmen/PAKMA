package de.uniwuerzburg.physik.pakma.gui;

/**
 * ToolBarButton definiert das Interface, das den beiden
 * Implementierungen ToolBarPushButton und ToolBarRadioButton
 * gemeinsam ist.
 *
 * @version $Revision: 1.6 $
 **/

public interface ToolBarButton {
    public View getView();
    public boolean isSelected();
    public void showText();
    public void hideText();
    public Object getArgument();
    public void setArgument( Object arg );
}

