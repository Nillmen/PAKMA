package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.awt.*;

/**
 * Diese Klasse repr&auml;sentiert ein 3D-Koordinatensystem
 */
public class Scale3D extends AbstractObject3D
{
	private Point3D[] scalePoints = new Point3D[8];
	private Face3D[] scaleFaces = new Face3D[6];

	private final Polygon3DComparator faceComp = new Polygon3DComparator();
	private final int ms = Plotter3DWidget.MESH_SIZE/2;

	// Anzahl der Skalenstriche entlang den jeweiligen Achsen
	private int xTicks;
	private int yTicks;
	private int zTicks;

/**
 * Konstruktor
 */
  public Scale3D (Engine3D e, int xTicks, int yTicks, int zTicks)
  {
		super(e);
		
		this.xTicks = xTicks;
		this.yTicks = yTicks;
		this.zTicks = zTicks;
		
		// Eckpunkte des umgebenden W�rfels initialisieren
		// jedes Arrayelement erzeugen
		scalePoints[0] = new Point3D(-ms,-ms,-ms);
		scalePoints[1] = new Point3D( ms,-ms,-ms);
		scalePoints[2] = new Point3D( ms, ms,-ms);
		scalePoints[3] = new Point3D(-ms, ms,-ms);
		scalePoints[4] = new Point3D(-ms,-ms, ms);
		scalePoints[5] = new Point3D( ms,-ms, ms);
		scalePoints[6] = new Point3D( ms, ms, ms);
		scalePoints[7] = new Point3D(-ms, ms, ms);

		// Seitenfl�chen erzeugen und initialisieren
		scaleFaces[0] = new Face3D(this.e, new Point3D[] {scalePoints[0],scalePoints[1],scalePoints[2],scalePoints[3]}, xTicks, yTicks);  // Unten
		scaleFaces[1] = new Face3D(this.e, new Point3D[] {scalePoints[3],scalePoints[2],scalePoints[6],scalePoints[7]}, xTicks, zTicks);  // Hinten
		scaleFaces[2] = new Face3D(this.e, new Point3D[] {scalePoints[0],scalePoints[3],scalePoints[7],scalePoints[4]}, yTicks, zTicks);  // Links
		scaleFaces[3] = new Face3D(this.e, new Point3D[] {scalePoints[4],scalePoints[7],scalePoints[6],scalePoints[5]}, xTicks, yTicks);  // Oben
		scaleFaces[4] = new Face3D(this.e, new Point3D[] {scalePoints[0],scalePoints[4],scalePoints[5],scalePoints[1]}, xTicks, zTicks);  // Vorne
		scaleFaces[5] = new Face3D(this.e, new Point3D[] {scalePoints[1],scalePoints[5],scalePoints[6],scalePoints[2]}, yTicks, zTicks);  // Rechts
  }


	public void draw (Graphics g)
	{
		g.setColor(Color.darkGray);
		
		for (int i = 0; i < scaleFaces.length; ++i)
		{
			Face3D f = scaleFaces[i];
//			Face3D f = scaleFaces[0];

			f.transform(this.tr);
			// Nur die hintersten Fl�chen zeichnen
			if (f.getNormal().getY() > 0)
			{
				f.draw(g);
			}
		}

	}




// -----------------------------------------------------------------------------

// Stellte eine "Seitenwand" des Koordinatensystems dar
	private class Face3D extends Polygon3D
	{
		private int uTicks;
		private int vTicks;
		private Point3D[] uPoints;  // Endpunkte der Unterteilungslinien
		private Point3D[] vPoints;
		private Point3D[] uPointsRot;  // Rotierte Punkte
		private Point3D[] vPointsRot;

		public Face3D (Engine3D e, Point3D[] facePoints, int uTicks, int vTicks)
		{
			super(e, Engine3D.WIREFRAME, facePoints);

			this.uTicks = uTicks; // Randlinie mit ber�cksichtigen
			this.vTicks = vTicks;
			this.uPoints = new Point3D[2 * (uTicks+1)];  // Anfangs- und Endpunkt
			this.vPoints = new Point3D[2 * (vTicks+1)];
			this.uPointsRot = new Point3D[2 * (uTicks+1)];  // Rotierte Anfangs- und Endpunkt
			this.vPointsRot = new Point3D[2 * (vTicks+1)];

			double uXincDown = (facePoints[1].getX() - facePoints[0].getX()) / (double)uTicks;  // Die einzelnen Increments f�r u-Richtung berechnen
			double uXincUp = (facePoints[2].getX() - facePoints[3].getX()) / (double)uTicks;
			double uYincDown = (facePoints[1].getY() - facePoints[0].getY()) / (double)uTicks;
			double uYincUp = (facePoints[2].getY() - facePoints[3].getY()) / (double)uTicks;
			double uZincDown = (facePoints[1].getZ() - facePoints[0].getZ()) / (double)uTicks;
			double uZincUp = (facePoints[2].getZ() - facePoints[3].getZ()) / (double)uTicks;

			double vXincDown = (facePoints[3].getX() - facePoints[0].getX()) / (double)vTicks;  // Die einzelnen Increments f�r v-Richtung berechnen
			double vXincUp = (facePoints[2].getX() - facePoints[1].getX()) / (double)vTicks;
			double vYincDown = (facePoints[3].getY() - facePoints[0].getY()) / (double)vTicks;
			double vYincUp = (facePoints[2].getY() - facePoints[1].getY()) / (double)vTicks;
			double vZincDown = (facePoints[3].getZ() - facePoints[0].getZ()) / (double)vTicks;
			double vZincUp = (facePoints[2].getZ() - facePoints[1].getZ()) / (double)vTicks;

			int c = 0;  // Counter  f�r uPoints
			for(int i = 0; i <= uTicks; ++i)
			{
				uPoints[c] = new Point3D(facePoints[0].getX()+(i*uXincDown), facePoints[0].getY()+(i*uYincDown), facePoints[0].getZ()+(i*uZincDown));
				uPointsRot[c] = new Point3D(uPoints[c++]);
				uPoints[c] = new Point3D(facePoints[3].getX()+(i*uXincUp), facePoints[3].getY()+(i*uYincUp), facePoints[3].getZ()+(i*uZincUp));
				uPointsRot[c] = new Point3D(uPoints[c++]);
			}

			c = 0;  // Counter  f�r vPoints
			for(int i = 0; i <= vTicks; ++i)
			{
				vPoints[c] = new Point3D(facePoints[0].getX()+(i*vXincDown), facePoints[0].getY()+(i*vYincDown), facePoints[0].getZ()+(i*vZincDown));
				vPointsRot[c] = new Point3D(vPoints[c++]);
				vPoints[c] = new Point3D(facePoints[1].getX()+(i*vXincUp), facePoints[1].getY()+(i*vYincUp), facePoints[1].getZ()+(i*vZincUp));
				vPointsRot[c] = new Point3D(vPoints[c++]);
			}

		}


		public void transform(Transform3D tr)
		{
			super.transform(tr);
			uPointsRot = this.e.transform(uPoints, this.tr);
			vPointsRot = this.e.transform(vPoints, this.tr);
		}


/**
 * Implementation der abstrakten Methode draw(Graphics) aus AbstractObject3D
 */
		public void draw(Graphics g)
		{

			for(int i = 0; i < uPointsRot.length-1; i+=2)
			{
				Point p1 = e.project(uPointsRot[i]);
				Point p2 = e.project(uPointsRot[i+1]);
				g.drawLine((int)p1.getX(), (int)p1.getY(), (int)p2.getX(), (int)p2.getY());
			}
			
			for(int i = 0; i < vPointsRot.length-1; i+=2)
			{
				Point p1 = e.project(vPointsRot[i]);
				Point p2 = e.project(vPointsRot[i+1]);
				g.drawLine((int)p1.getX(), (int)p1.getY(), (int)p2.getX(), (int)p2.getY());
			}
		}			
	
	}

}
