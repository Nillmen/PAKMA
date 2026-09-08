package de.uniwuerzburg.physik.pakma.gui.dlg;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JTextField;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.gauges.*;


public class ScaledGaugeDialogSheet extends PropertyDialogSheetIA
{
  // Alle Labels definieren
  private JLabel lText = new JLabel( LT( "Label" ) );
  private JLabel lMin = new JLabel( LT( "Minimum" ) );
  private JLabel lMax = new JLabel( LT( "Maximum" ) );
  private JLabel lTickSpacing = new JLabel( LT( "Graduation" ) );
  private JLabel lMajorTicks = new JLabel( LT( "Spacing" ) );
  private JLabel lValue = new JLabel( LT( "Measurement" ) );

  // Die Textfelder definieren
  private JTextField tText = new JTextField(12);
  private JTextField tMin = new JTextField(12);
  private JTextField tMax = new JTextField(12);
  private JTextField tTickSpacing = new JTextField(12);
  private JTextField tMajorTicks = new JTextField(12);
  private JTextField tValue = new JTextField(12);

  public ScaledGaugeDialogSheet(PropertyDialog owner, String title)
  {
    super(owner, title);

		setLayout(new TableLayout("lf", 10));
		add(lText);
		add(tText);
    add(lMin);
    add(tMin);
    add(lMax);
    add(tMax);
    add(lTickSpacing);
    add(tTickSpacing);
    add(lMajorTicks);
    add(tMajorTicks);
    add(lValue);
    add(tValue);

  }

  public void loadProperties(Model model) {
    WidgetModel wm = (WidgetModel)model;
		tMin.setText( String.valueOf( wm.getDouble( ScaledGaugeWidget.ATTR_MIN ) ) );
    tMax.setText( String.valueOf( wm.getDouble( ScaledGaugeWidget.ATTR_MAX ) ) );
    tTickSpacing.setText( String.valueOf( wm.getDouble( ScaledGaugeWidget.ATTR_TICKSTEP ) ) );
    tMajorTicks.setText( String.valueOf( wm.getInt( ScaledGaugeWidget.ATTR_TICKRATIO ) ) );
    tText.setText( wm.getString( ScaledGaugeWidget.ATTR_TEXT ) );
    tValue.setText( wm.getString( AbstractGauge.ATTR_TERM_VALUE ) );
    if ( tValue.getText().equals("") ) tValue.setText( String.valueOf( wm.getString( AbstractGauge.ATTR_VALUE ) ) );
  }

	public JComponent getStandardInputTarget()
	{
		return tText;
	}
	
  public void saveProperties(Model model)
  {
    WidgetModel wm = (WidgetModel)model;
		int i;
    double d;
    wm.beginTransaction();
    try {
    	 d = Double.parseDouble( tMin.getText() ); 
    	 wm.setDouble( ScaledGaugeWidget.ATTR_MIN, d );
    	 }
    catch(NumberFormatException e) {}
    try {
    	 d = Double.parseDouble( tMax.getText() ); 
    	 wm.setDouble( ScaledGaugeWidget.ATTR_MAX, d );
    	 }
    catch(NumberFormatException e) {}
    try {
    	 d = Double.parseDouble( tTickSpacing.getText() ); 
    	 wm.setDouble( ScaledGaugeWidget.ATTR_TICKSTEP, d );
    	 }
    catch(NumberFormatException e) {}
    try {
    	 i = Integer.parseInt( tMajorTicks.getText() ); 
    	 wm.setInt( ScaledGaugeWidget.ATTR_TICKRATIO, i );
    	 }
    catch(NumberFormatException e) {}
    try {
    	d = Double.parseDouble( tValue.getText() );
    	wm.remove( AbstractGauge.ATTR_TERM_VALUE );
    	wm.setDouble( AbstractGauge.ATTR_VALUE, d );
    	}
    catch(NumberFormatException e) {
    	wm.setString( AbstractGauge.ATTR_TERM_VALUE, tValue.getText() );
    	wm.setDouble( AbstractGauge.ATTR_VALUE, 0.0 );
	}
    if ( !tText.getText().equals("") ) wm.setString( ScaledGaugeWidget.ATTR_TEXT, tText.getText() );
    else wm.remove( ScaledGaugeWidget.ATTR_TEXT );
    wm.endTransaction();
  }

}


