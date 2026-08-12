import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const revalidate = 0; // dynamic data

function getEscalationsFilePath() {
  return path.join(process.cwd(), '..', 'backend', 'escalations.json');
}

export async function GET() {
  try {
    const filePath = getEscalationsFilePath();

    if (!fs.existsSync(filePath)) {
      return NextResponse.json({ escalations: [] });
    }

    const fileContent = fs.readFileSync(filePath, 'utf-8');
    const data = JSON.parse(fileContent || '[]');
    return NextResponse.json({ escalations: data });
  } catch (error) {
    if (error instanceof Error) {
      return new NextResponse(error.message, { status: 500 });
    }
    return new NextResponse('Internal Server Error', { status: 500 });
  }
}

export async function POST(req: Request) {
  try {
    const body = await req.json().catch(() => ({}));
    const filePath = getEscalationsFilePath();

    let existingData = [];
    if (fs.existsSync(filePath)) {
      try {
        const fileContent = fs.readFileSync(filePath, 'utf-8');
        existingData = JSON.parse(fileContent || '[]');
      } catch {
        existingData = [];
      }
    }

    if (body.action === 'resolve' && body.escalation_id) {
      existingData = existingData.map((item: { escalation_id?: string; [key: string]: unknown }) =>
        item.escalation_id === body.escalation_id ? { ...item, status: 'RESOLVED' } : item
      );
      fs.writeFileSync(filePath, JSON.stringify(existingData, null, 2), 'utf-8');
      return NextResponse.json({
        status: 'success',
        message: `Ticket ${body.escalation_id} resolved`,
      });
    }

    // Otherwise append new escalation ticket if posted directly
    const refNum = Math.floor(1000 + Math.random() * 9000);
    const newTicket = {
      escalation_id: body.escalation_id || `ESC-2026-${refNum}`,
      user_id: body.user_id || 'user_123',
      caller_name: body.caller_name || 'Caller',
      contact_info: body.contact_info || body.user_id || '+919876543210',
      reason: body.reason || 'Human Assistance Requested',
      symptoms_summary: body.symptoms_summary || 'General health assistance request',
      agent_checks: body.agent_checks || 'Initial triage checked by voice agent',
      urgency: body.urgency || 'Urgent',
      language: body.language || 'English',
      preferred_followup: body.preferred_followup || 'Phone Call',
      status: 'OPEN',
      created_at: new Date().toISOString(),
    };

    existingData.unshift(newTicket);
    fs.writeFileSync(filePath, JSON.stringify(existingData, null, 2), 'utf-8');

    return NextResponse.json({ status: 'success', ticket: newTicket });
  } catch (error) {
    if (error instanceof Error) {
      return new NextResponse(error.message, { status: 500 });
    }
    return new NextResponse('Internal Server Error', { status: 500 });
  }
}
