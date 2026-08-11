import { NextResponse } from 'next/server';

export const revalidate = 0;

export async function POST(req: Request) {
  try {
    const body = await req.json().catch(() => ({}));

    const phoneNumber = body.phone_number || body.to || '+1234567890';
    const useCase = body.use_case || 'medication_reminder';
    const patientName = body.patient_name || body.name || 'Valued Patient';
    const details = body.details || '';
    const sipUri = body.sip_uri || undefined;

    // Construct outbound call metadata
    const roomMetadata = {
      call_direction: 'outbound',
      use_case: useCase,
      patient_name: patientName,
      phone_number: phoneNumber,
      reason:
        useCase === 'medication_reminder'
          ? `Medication and Vaccination Reminder: ${details || 'Polio and DPT booster scheduled for tomorrow'}`
          : `Triage Escalation Follow-up: ${details || 'Follow-up after reported chest pain/fever during triage'}`,
      details: details,
      sip_uri: sipUri,
    };

    const roomName = `outbound_${useCase}_${Date.now()}`;

    return NextResponse.json({
      status: 'success',
      message: `Outbound call initiated for ${patientName} (${phoneNumber})`,
      use_case: useCase,
      room_name: roomName,
      metadata: roomMetadata,
    });
  } catch (error) {
    if (error instanceof Error) {
      return new NextResponse(error.message, { status: 500 });
    }
    return new NextResponse('Internal Server Error', { status: 500 });
  }
}
