package de.uniwuerzburg.physik.pakma.gui.widget.gauges;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Point;
import java.util.Observable;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.dlg.*;



/**
 * Basisklasse aller Anzeigeinstrumente mit Skala
 **/
public abstract class ScaledGaugeWidget extends AbstractGauge {
	final static public String ATTR_TEXT = "text";
	final static public String ATTR_MIN = "min";
	final static public String ATTR_MAX = "max";
	final static public String ATTR_TICKSTEP = "tickstep";
	final static public String ATTR_TICKRATIO = "tickratio";

	protected double min, max;     // Minimum und Maximum der Skala
	protected double tickSpacing;  // Abstand zwischen zwei Teilstrichen
	protected int majorTicks;      // Anzahl kleiner Striche zw. zwei gro�en
	protected int x, y;            // Mittelpunkt des Skalenkreises/Zeigers
	protected String text;         // Beschreibung des Me�ger�ts

	public ScaledGaugeWidget( WidgetModel model,
														double min, double max,
														double tickSpacing,
														int majorTicks,
														String text ) {
		super( model );
		this.setBackground( Color.white );
		this.min = min;
		this.max = max;
		this.tickSpacing = tickSpacing;
		this.majorTicks = majorTicks;
		this.text = text;
	}

	public ScaledGaugeWidget() {
		this( null, 0.0, 1.0, 0.1, 5, "" );
	}

//	public AbstractDialog getPropertyDialog( WidgetModel model ) {
//		return new ScaledGaugeDialog( model );
//	}

	public PropertyDialog createPropertyDialog() {
		Model model = getModel();
		PropertyDialog pd = super.createPropertyDialog();
		if ( pd==null )
			pd = new PropertyDialog( model );
		PropertyDialogSheet s = new ScaledGaugeDialogSheet(pd, model.getName());
		pd.addSheet( s , PropertyDialog.FRONT);
		return pd;
	}    

	public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
		super.initializeModel( wm, pos, size );
		wm.setDouble( ATTR_MIN, 0.0 );
		wm.setDouble( ATTR_MAX, 1.0 );
		wm.setDouble( ATTR_TICKSTEP, 0.1 );
		wm.setInt( ATTR_TICKRATIO, 5 );
	}

	public void update( Observable o ) {
		super.update( o );
		min = model.getDouble( ATTR_MIN, 0.0 );
		max = model.getDouble( ATTR_MAX, 1.0 );
		if ( min==max )
			max = min+1.0;
		else if ( max<min ) {
			double tmp = min;
			min = max;
			max = tmp;
		}
		tickSpacing = model.getDouble( ATTR_TICKSTEP, (max-min)/10 );
		if ( tickSpacing<=0 )
			tickSpacing = (max-min)/10;
		majorTicks = model.getInt( ATTR_TICKRATIO, 5 );
		if ( majorTicks<=0 )
			majorTicks = 1;
		text = model.getString( ATTR_TEXT );
	}
}

